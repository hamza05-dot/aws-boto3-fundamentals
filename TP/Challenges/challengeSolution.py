import time
import urllib.request
import urllib.error
from datetime import datetime, timezone

from botocore.exceptions import ClientError, WaiterError

LAB_TAG = {"Key": "CreatedBy", "Value": "boto3-lab"}
WEB_SG_NAME = "boto3-lab-web"
T3_MICRO_HOURLY_USD = 0.0104          # on-demand Linux, us-east-1
WAIT = {"Delay": 15, "MaxAttempts": 40}  # 10-minute ceiling for every waiter

def error_code(err):
    """The AWS error code, e.g. 'InvalidGroup.Duplicate'."""
    return err.response["Error"]["Code"]


# Step 1 - Security group 

def get_default_vpc_id():
    response = ec2.describe_vpcs(Filters=[{"Name": "isDefault", "Values": ["true"]}])
    return response["Vpcs"][0]["VpcId"]


def get_or_create_web_security_group():
    vpc_id = get_default_vpc_id()
    try:
        response = ec2.create_security_group(
            GroupName=WEB_SG_NAME,
            Description="HTTP access for the boto3 lab web servers",
            VpcId=vpc_id,
            # Tagged at creation, exactly like the instances, so option 9 finds it.
            TagSpecifications=[{
                "ResourceType": "security-group",
                "Tags": [{"Key": "Name", "Value": WEB_SG_NAME}, LAB_TAG],
            }],
        )
        group_id = response["GroupId"]
        print(f"Created security group {group_id} ({WEB_SG_NAME})")
    except ClientError as err:
        # STRETCH 1: running option 10 twice must not crash -> reuse the group.
        if error_code(err) != "InvalidGroup.Duplicate":
            raise
        existing = ec2.describe_security_groups(Filters=[
            {"Name": "group-name", "Values": [WEB_SG_NAME]},
            {"Name": "vpc-id", "Values": [vpc_id]},
        ])
        group_id = existing["SecurityGroups"][0]["GroupId"]
        print(f"Reusing existing security group {group_id} ({WEB_SG_NAME})")

    # A new security group allows NOTHING inbound: open port 80 to everyone.
    try:
        ec2.authorize_security_group_ingress(
            GroupId=group_id,
            IpPermissions=[{
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            }],
        )
    except ClientError as err:
        # Same idempotency idea: the rule already exists on a reused group.
        if error_code(err) != "InvalidPermission.Duplicate":
            raise

    return group_id



# Step 2 - User Data

def build_user_data(student_name):
    """
    Runs ONCE, as root, on first boot. boto3 base64-encodes it for us.
    $(hostname -f) is evaluated ON the server, so with 2 instances each
    page shows a different hostname (STRETCH 3) from the same script.
    """
    return f"""#!/bin/bash
dnf install -y httpd
echo "<h1>Hello from $(hostname -f)</h1><p>Deployed by {student_name}</p>" > /var/www/html/index.html
systemctl enable --now httpd
"""



# Step 5 - BONUS: HTTP check
def check_http(url, attempts=6, delay=10):
    """
    instance_status_ok means the OS booted, NOT that Apache is serving.
    AWS knows nothing about our software, so no waiter exists for this:
    we poll ourselves. That is the only place time.sleep is acceptable.
    """
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                return resp.status, resp.reason
        except (urllib.error.URLError, OSError):
            if attempt < attempts:
                time.sleep(delay)
    return None, "no response"

# Option 10 - Deploy Web Server 

def deploy_web_server():
    name = input("Name tag for the instance: ").strip() or "web"
    student = input("Your name (shown on the page): ").strip() or "a student"
    count = 2 if input("How many servers? (1 or 2) [1]: ").strip() == "2" else 1

    group_id = get_or_create_web_security_group()
    ami_id = get_latest_amazon_linux_ami()

    # MinCount = MaxCount -> all or nothing, in ONE API call.
    response = ec2.run_instances(
        ImageId=ami_id,
        InstanceType="t3.micro",
        MinCount=count,
        MaxCount=count,
        KeyName="vockey",
        SecurityGroupIds=[group_id],
        UserData=build_user_data(student),
        TagSpecifications=[{
            "ResourceType": "instance",
            "Tags": [{"Key": "Name", "Value": name}, LAB_TAG],
        }],
    )
    ids = [i["InstanceId"] for i in response["Instances"]]
    for i in response["Instances"]:
        print(f"Launched {i['InstanceId']}, state = {i['State']['Name']}")

    # Step 3 - wait TWICE:
    #   instance_running   -> the machine is started
    #   instance_status_ok -> both status checks pass, the OS has booted
    try:
        print("Waiting for 'running' ...", end=" ", flush=True)
        ec2.get_waiter("instance_running").wait(InstanceIds=ids, WaiterConfig=WAIT)
        print("done")
        print("Waiting for status checks ...", end=" ", flush=True)
        ec2.get_waiter("instance_status_ok").wait(InstanceIds=ids, WaiterConfig=WAIT)
        print("done")
    except WaiterError:
        print("\nTimed out. Check the Console.")
        return

    # Step 4 - the public IP was not in the run_instances response: describe again.
    detail = ec2.describe_instances(InstanceIds=ids)
    for res in detail["Reservations"]:
        for inst in res["Instances"]:
            ip = inst.get("PublicIpAddress")
            if not ip:
                print(f"{inst['InstanceId']}: no public IP assigned")
                continue
            url = f"http://{ip}"
            print(f"{inst['InstanceId']}  Open: {url}")
            status, reason = check_http(url)
            print(f"  HTTP check: {status} {reason}" if status
                  else f"  HTTP check failed ({reason})")


# Option 9 - CLEAN UP
def delete_security_group_with_retry(group_id, attempts=6, delay=10):
    """
    Even after 'instance_terminated', AWS may need a few seconds to release
    the network interface still linked to the group -> DependencyViolation.
    Retry a few times instead of failing.
    """
    for attempt in range(1, attempts + 1):
        try:
            ec2.delete_security_group(GroupId=group_id)
            return True
        except ClientError as err:
            if error_code(err) == "DependencyViolation" and attempt < attempts:
                time.sleep(delay)
            else:
                print(f"  Could not delete {group_id}: {error_code(err)}")
                return False


def cleanup_lab():
    response = ec2.describe_instances(Filters=[
        {"Name": "tag:CreatedBy", "Values": [LAB_TAG["Value"]]},
        {"Name": "instance-state-name",
         "Values": ["pending", "running", "stopping", "stopped"]},
    ])
    ids = [inst["InstanceId"]
           for res in response["Reservations"]
           for inst in res["Instances"]]

    groups = ec2.describe_security_groups(Filters=[
        {"Name": "tag:CreatedBy", "Values": [LAB_TAG["Value"]]},
    ])["SecurityGroups"]

    if not ids and not groups:
        print("Nothing to clean up.")
        return

    print("These resources will be deleted:")
    for iid in ids:
        print(f"  instance       {iid}")
    for g in groups:
        print(f"  security group {g['GroupId']}")

    if input("Type YES to confirm: ").strip() != "YES":
        print("Cancelled.")
        return

    # THE TRAP: order matters. terminate_instances only STARTS termination.
    # Deleting the group now raises DependencyViolation because the instance
    # still uses it. Wait for 'terminated' FIRST, then delete the groups.
    if ids:
        ec2.terminate_instances(InstanceIds=ids)
        print("Waiting for all instances to terminate ...")
        try:
            ec2.get_waiter("instance_terminated").wait(InstanceIds=ids, WaiterConfig=WAIT)
        except WaiterError:
            print("Timed out. Security groups NOT deleted.")
            return

    deleted = sum(delete_security_group_with_retry(g["GroupId"]) for g in groups)
    print(f"Terminated {len(ids)} instance(s). Deleted {deleted} security group(s).")



# Option 11 - cost estimate
def cost_estimate():
    """
    Uptime = now - LaunchTime (both in UTC). LaunchTime resets after a
    stop/start, so this is the cost of the current run only.
    """
    response = ec2.describe_instances(Filters=[
        {"Name": "tag:CreatedBy", "Values": [LAB_TAG["Value"]]},
        {"Name": "instance-state-name", "Values": ["running"]},
    ])
    instances = [i for r in response["Reservations"] for i in r["Instances"]]
    if not instances:
        print("No running lab instances - cost is zero.")
        return

    now = datetime.now(timezone.utc)
    total = 0.0
    for inst in instances:
        hours = (now - inst["LaunchTime"]).total_seconds() / 3600
        cost = hours * T3_MICRO_HOURLY_USD
        total += cost
        print(f"{inst['InstanceId']}  up {hours:6.2f} h  -> ${cost:.4f}")

    per_day = len(instances) * T3_MICRO_HOURLY_USD * 24
    print(f"Total so far : ${total:.4f}")
    print(f"If forgotten : ${per_day:.2f}/day, ${per_day * 30:.2f}/month")
