#!/usr/bin/env python3
"""Image gallery test: S3 + DynamoDB + EC2 web server, then full cleanup.

Needs in the same folder: photo.png and user_data.sh (given in the test).
"""

import os
import mimetypes
from datetime import datetime

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# ---------- settings ----------
NAME = "hamza"
IMAGE_PATH = "photo.jpeg"

BUCKET = f"{NAME}-gallery-2026"
TABLE_NAME = f"{NAME}_Images"
SG_NAME = f"{NAME}-gallery-sg"
IMAGE_ID = os.path.basename(IMAGE_PATH)      # photo.png
IMAGE_KEY = f"images/{IMAGE_ID}"             # images/photo.png

session = boto3.session.Session()
REGION = session.region_name or "us-east-1"

s3 = session.client("s3", region_name=REGION)
ec2 = session.client("ec2", region_name=REGION)
ssm = session.client("ssm", region_name=REGION)
dynamodb = session.resource("dynamodb", region_name=REGION)


# ---------- Part 0 ----------
def whoami():
    """Task 0.1 - account, ARN and region (region read from a Session)."""
    identity = session.client("sts", region_name=REGION).get_caller_identity()
    print("Account:", identity["Account"])
    print("ARN    :", identity["Arn"])
    print("Region :", REGION)
    return REGION


def print_error(e):
    """Task 0.2 - readable error message, no traceback."""
    if isinstance(e, NoCredentialsError):
        print("No AWS credentials found. Start the lab and renew your credentials.")
    else:
        code = e.response["Error"]["Code"]
        message = e.response["Error"]["Message"]
        if code in ("ExpiredToken", "ExpiredTokenException"):
            print("Your session has expired. Restart the lab and renew your credentials.")
        else:
            print(f"AWS error {code}: {message}")


# ---------- Part 1 : S3 ----------
def create_bucket():
    """Task 1.1"""
    try:
        s3.create_bucket(Bucket=BUCKET)
        print(f"Bucket {BUCKET} created.")
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "BucketAlreadyOwnedByYou":
            print(f"You already own the bucket {BUCKET}.")
        elif code == "BucketAlreadyExists":
            print(f"The name {BUCKET} is already used by someone else.")
        else:
            raise


def upload_image():
    """Task 1.2 - upload with the content type."""
    content_type = mimetypes.guess_type(IMAGE_PATH)[0] or "application/octet-stream"
    s3.upload_file(
        IMAGE_PATH, BUCKET, IMAGE_KEY,
        ExtraArgs={"ContentType": content_type},
    )
    print(f"Uploaded {IMAGE_PATH} to s3://{BUCKET}/{IMAGE_KEY} ({content_type})")


def list_bucket():
    """Task 1.3 - every object with its size, using a paginator."""
    paginator = s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=BUCKET):
        for obj in page.get("Contents", []):
            print(f"{obj['Key']}  {obj['Size']} bytes")


# ---------- Part 2 : DynamoDB ----------
def create_table():
    """Task 2.1"""
    try:
        table = dynamodb.create_table(
            TableName=TABLE_NAME,
            KeySchema=[{"AttributeName": "image_id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "image_id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        table.wait_until_exists()          # waits until the table is ACTIVE
        print(f"Table {TABLE_NAME} is ACTIVE.")
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceInUseException":
            print("The table already exists.")
        else:
            raise


def save_metadata():
    """Task 2.2"""
    table = dynamodb.Table(TABLE_NAME)
    table.put_item(Item={
        "image_id": IMAGE_ID,
        "file_size_bytes": os.path.getsize(IMAGE_PATH),
        "content_type": mimetypes.guess_type(IMAGE_PATH)[0],
        "uploaded_by": NAME,
        "uploaded_at": datetime.now().isoformat(),
    })
    print("Details saved in DynamoDB.")


def read_metadata(image_id):
    """Task 2.3"""
    table = dynamodb.Table(TABLE_NAME)
    response = table.get_item(Key={"image_id": image_id})
    if "Item" not in response:
        print(f"No image with image_id '{image_id}'.")
        return
    for key, value in response["Item"].items():
        print(f"{key}: {value}")


# ---------- Part 3 : EC2 ----------
def create_security_group():
    """Task 3.1 - given in the test. Reuses the group if it already exists."""
    try:
        response = ec2.create_security_group(
            GroupName=SG_NAME,
            Description="Image gallery web server - port 80",
        )
    except ClientError as e:
        if e.response["Error"]["Code"] != "InvalidGroup.Duplicate":
            raise
        found = ec2.describe_security_groups(
            Filters=[{"Name": "group-name", "Values": [SG_NAME]}])
        sg_id = found["SecurityGroups"][0]["GroupId"]
        print(f"Reusing existing security group {sg_id}")
        return sg_id

    sg_id = response["GroupId"]
    ec2.authorize_security_group_ingress(
        GroupId=sg_id,
        IpPermissions=[{
            "IpProtocol": "tcp",
            "FromPort": 80,
            "ToPort": 80,
            "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
        }],
    )
    return sg_id


def get_ami():
    """Task 3.2 - latest Amazon Linux 2023 AMI from SSM."""
    response = ssm.get_parameter(
        Name="/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
    )
    return response["Parameter"]["Value"]


def launch_server(sg_id, region):
    """Task 3.3 and 3.4"""
    with open("user_data.sh") as f:
        script = f.read()

    script = (script
              .replace("__BUCKET__",    BUCKET)
              .replace("__TABLE__",     TABLE_NAME)
              .replace("__REGION__",    region)
              .replace("__IMAGE_KEY__", IMAGE_KEY)
              .replace("__IMAGE_ID__",  IMAGE_ID))

    response = ec2.run_instances(
        ImageId=get_ami(),
        InstanceType="t3.micro",
        KeyName="vockey",
        MinCount=1,
        MaxCount=1,
        SecurityGroupIds=[sg_id],
        IamInstanceProfile={"Name": "LabInstanceProfile"},
        UserData=script,
        TagSpecifications=[{
            "ResourceType": "instance",
            "Tags": [
                {"Key": "Name", "Value": f"{NAME}-gallery"},
                {"Key": "Owner", "Value": NAME},
            ],
        }],
    )
    instance_id = response["Instances"][0]["InstanceId"]
    print("Instance launched:", instance_id)

    ec2.get_waiter("instance_running").wait(InstanceIds=[instance_id])

    info = ec2.describe_instances(InstanceIds=[instance_id])
    ip = info["Reservations"][0]["Instances"][0]["PublicIpAddress"]
    print(f"Open this in your browser:  http://{ip}")
    return instance_id


# ---------- Part 4 : cleanup ----------
def cleanup(instance_id=None, sg_id=None):
    """Task 4.2 - the order matters. Each step is safe if the resource is missing."""
    # 1. terminate the instance and wait until it is really terminated
    if instance_id:
        ec2.terminate_instances(InstanceIds=[instance_id])
        ec2.get_waiter("instance_terminated").wait(InstanceIds=[instance_id])
        print("Instance terminated.")

    # 2. delete the security group (only possible once the instance is gone)
    if sg_id:
        ec2.delete_security_group(GroupId=sg_id)
        print("Security group deleted.")

    # 3. empty the bucket, then delete it
    try:
        paginator = s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=BUCKET):
            for obj in page.get("Contents", []):
                s3.delete_object(Bucket=BUCKET, Key=obj["Key"])
        s3.delete_bucket(Bucket=BUCKET)
        print("Bucket deleted.")
    except ClientError as e:
        if e.response["Error"]["Code"] != "NoSuchBucket":
            raise

    # 4. delete the DynamoDB table
    try:
        table = dynamodb.Table(TABLE_NAME)
        table.delete()
        table.wait_until_not_exists()
        print("Table deleted.")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceNotFoundException":
            raise


# ---------- main ----------
def main():
    if not os.path.exists(IMAGE_PATH) or not os.path.exists("user_data.sh"):
        print(f"Put {IMAGE_PATH} and user_data.sh in this folder first.")
        return

    sg_id = instance_id = None
    try:
        region = whoami()

        create_bucket()
        upload_image()
        list_bucket()

        create_table()
        save_metadata()
        read_metadata(IMAGE_ID)

        sg_id = create_security_group()
        instance_id = launch_server(sg_id, region)

        input("Take your screenshot (gallery.png), then press Enter to clean up...")
    except (ClientError, NoCredentialsError) as e:
        print_error(e)
    finally:
        # runs on success, on error and on Ctrl+C: never leave resources running
        try:
            cleanup(instance_id, sg_id)
        except (ClientError, NoCredentialsError) as e:
            print("Cleanup problem:")
            print_error(e)


if __name__ == "__main__":
    main()
