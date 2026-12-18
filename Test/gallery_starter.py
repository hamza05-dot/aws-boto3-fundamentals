import mimetypes
import os
import sys
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError, NoCredentialsError, WaiterError

STUDENT = "CHANGE_ME"                  

BUCKET = f"{STUDENT}-gallery-2026"
TABLE_NAME = f"{STUDENT}_Images"
SG_NAME = f"{STUDENT}-gallery-web"

IMAGE_FILE = "photo.png"                  # your image, in this folder
IMAGE_ID = os.path.basename(IMAGE_FILE)   # "photo.png"
IMAGE_KEY = "images/" + IMAGE_ID          # "images/photo.png"

AMI_PARAM = ("/aws/service/ami-amazon-linux-latest/"
             "al2023-ami-kernel-default-x86_64")
INSTANCE_PROFILE = "LabInstanceProfile"
INSTANCE_TYPE = "t3.micro"
KEY_NAME = "vockey"

session = boto3.session.Session()
REGION = session.region_name or "us-east-1"

s3 = session.client("s3", region_name=REGION)
ec2 = session.client("ec2", region_name=REGION)
ssm = session.client("ssm", region_name=REGION)
sts = session.client("sts", region_name=REGION)
dynamodb = session.resource("dynamodb", region_name=REGION)
ddb_client = session.client("dynamodb", region_name=REGION)



def show_identity():
    """
    TASK 0.1
    """
    # TODO
    print("TODO")


def explain(e):
    """
    TASK 0.2
    """
    # TODO
    print("TODO", e)


# ======================================================== PART 1 - S3 ====

def create_bucket():
    """
    TASK 1.1 
    """
    # TODO
    print("TODO: create_bucket")


def upload_image():
    """
    TASK 1.2 
    """
    # TODO
    print("TODO: upload_image")
    return None, None


def list_bucket():
    """
    TASK 1.3  (6 marks)
    """
    # TODO
    print("TODO: list_bucket")


# ======================================================== PART 2 - DDB ===

def create_table():
    """
    TASK 2.1 

    """
    # TODO
    print("TODO: create_table")


def save_metadata(size, content_type):
    """
    TASK 2.2  (9 marks)
    """
    # TODO
    print("TODO: save_metadata")


def read_metadata():
    """
    TASK 2.3  (5 marks)
    """
    # TODO
    print("TODO: read_metadata")


# ======================================================== PART 3 - EC2 ===

def load_user_data():
    """
    """
    with open("user_data.sh") as f:
        script = f.read()

    script = (script
              .replace("__BUCKET__", BUCKET)
              .replace("__TABLE__", TABLE_NAME)
              .replace("__REGION__", REGION)
              .replace("__IMAGE_KEY__", IMAGE_KEY)
              .replace("__IMAGE_ID__", IMAGE_ID))

    if "__" in script:
        print("WARNING: a placeholder was not replaced!")
    return script


def create_security_group():
    """
    TASK 3.1  COPY THIS FROM THE HANDOUT AS IT STANDS.

    Create the group, authorise TCP port 80 from 0.0.0.0/0,
    and RETURN the group id. Task 3.3 needs it.

    If it already exists you will get InvalidGroup.Duplicate - look the
    id up instead of crashing:
        ec2.describe_security_groups(
            Filters=[{"Name": "group-name", "Values": [SG_NAME]}])
    """
    # TODO
    print("TODO: create_security_group")
    return None


def get_latest_ami():
    """
    TASK 3.2 
    """
    # TODO
    print("TODO: get_latest_ami")
    return None


def launch_web_server(sg_id):
    """
    TASK 3.3   +  TASK 3.4 

    ec2.run_instances( ... ) with  parameters:
    """
    # TODO
    print("TODO: launch_web_server")


def show_url():
    """
    HELPER 
    """
    # TODO
    print("TODO: show_url")


def debug_console_output():
    """
    """
    try:
        response = ec2.describe_instances(Filters=[
            {"Name": "tag:Owner", "Values": [STUDENT]},
            {"Name": "instance-state-name", "Values": ["running"]},
        ])
        ids = [i["InstanceId"] for r in response["Reservations"]
               for i in r["Instances"]]
        if not ids:
            print("No running instance.")
            return
        out = ec2.get_console_output(InstanceId=ids[0]).get("Output", "")
        if not out:
            print("Console output not ready yet - wait a minute, try again.")
            return
        print("----- last 40 lines of the boot log -----")
        print("\n".join(out.splitlines()[-40:]))
        print("-----------------------------------------")
    except ClientError as e:
        explain(e)


# ======================================================== PART 4 =========

def cleanup():
    """
    TASK 4.2  
    """
    # TODO
    print("TODO: cleanup")


# ======================================================== MENU ===========

MENU = """
=========================================
            IMAGE GALLERY
=========================================
  1. Show my AWS identity        (0.1)
  2. Create the S3 bucket        (1.1)
  3. Upload the image            (1.2)
  4. List the bucket             (1.3)
  5. Create the DynamoDB table   (2.1)
  6. Save the image metadata     (2.2)
  7. Read the metadata back      (2.3)
  8. Create the security group   (3.1)
  9. Launch the web server       (3.3 + 3.4)
 10. Show the server URL
 11. Debug: the instance boot log
  C. CLEAN UP everything         (4.2)
  0. Exit
=========================================
"""


def main():
    if STUDENT == "CHANGE_ME":
        print("Set STUDENT at the top of this file to your own name first.")
        sys.exit(1)

    print(f"Region: {REGION}   Student: {STUDENT}")
    print(f"Bucket: {BUCKET}   Table: {TABLE_NAME}")

    size = content_type = None

    while True:
        print(MENU)
        choice = input("Choose an option: ").strip().upper()

        try:
            if choice == "0":
                print("Did you clean up?")
                sys.exit(0)
            elif choice == "1":
                show_identity()
            elif choice == "2":
                create_bucket()
            elif choice == "3":
                size, content_type = upload_image()
            elif choice == "4":
                list_bucket()
            elif choice == "5":
                create_table()
            elif choice == "6":
                if size is None and os.path.isfile(IMAGE_FILE):
                    size = os.path.getsize(IMAGE_FILE)
                    content_type = (mimetypes.guess_type(IMAGE_FILE)[0]
                                    or "image/png")
                save_metadata(size, content_type)
            elif choice == "7":
                read_metadata()
            elif choice == "8":
                create_security_group()
            elif choice == "9":
                sg_id = create_security_group()
                launch_web_server(sg_id)
            elif choice == "10":
                show_url()
            elif choice == "11":
                debug_console_output()
            elif choice == "C":
                cleanup()
            else:
                print("Invalid option.")

        except NoCredentialsError:
            print("No credentials found. Check ~/.aws/credentials")
        except ClientError as e:
            explain(e)
        except WaiterError:
            print("Timed out waiting. Check the AWS Console.")


if __name__ == "__main__":
    main()
