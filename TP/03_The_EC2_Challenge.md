### Challenge: "Hello from the Cloud"

In this challenge they launch one that **serves a real web page** they can open in their browser. Then they extend their cleanup so it removes everything the challenge created, not just the instance.

**What they build**

A new menu entry, **Deploy Web Server**, that does the following:

- **Creates a security group** called `boto3-lab-web` in the default VPC. Inbound HTTP (port 80) is allowed from `0.0.0.0/0`. The group is tagged `CreatedBy=boto3-lab` at creation.
- **Launches a t3.micro** with that security group and a **User Data** script. The script installs Apache and writes a page showing the student's name and the server's hostname.
- **Waits twice**:
- first with `instance_running`,
- then with `instance_status_ok`, so the OS has finished booting.
- **Prints the URL** `http://<public-ip>`.
- **Bonus:** checks the page from Python with `urllib.request` and prints the HTTP status code.

**Option 9 (cleanup) must be upgraded.** After the instances are terminated, it must also delete every security group tagged `CreatedBy=boto3-lab`.

**Hints to give students**

- `ec2.create_security_group(GroupName=..., Description=..., TagSpecifications=[{"ResourceType": "security-group", "Tags": [...]}])` returns a `GroupId`.
- `ec2.authorize_security_group_ingress(GroupId=..., IpPermissions=[{"IpProtocol": "tcp", "FromPort": 80, "ToPort": 80, "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}])`
- In `run_instances`, add `SecurityGroupIds=[group_id]` and `UserData=script`. boto3 base64-encodes the script for them.
- A starting User Data script for Amazon Linux 2023:

bash

#!/bin/bash

dnf install -y httpd

echo "<h1>Hello from $(hostname -f)</h1><p>Deployed by YOUR_NAME</p>" > /var/www/html/index.html

systemctl enable --now httpd

# The trap 

FIND IT YOURSELF !!!

**Optional stretch goals (for fast students)**

- If `boto3-lab-web` already exists, reuse it instead of crashing on `InvalidGroup.Duplicate`. This is the idempotency idea from `create_tags`.
- Display a cost estimate: uptime from `LaunchTime` × the t3.micro hourly price, so students see what forgetting cleanup would cost.
- Deploy 2 servers with different pages in a single `run_instances` call (`MinCount=2, MaxCount=2`), then list both URLs.
