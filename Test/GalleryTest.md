# Image Gallery — Test

Upload a picture to S3, record its details in DynamoDB, and let an EC2 web server display it.

### What you are building

You will put a picture from your own computer into the cloud, and end the test by opening a web page — served by a machine you created with Python — that displays that picture together with its details.

```text
  YOUR LAPTOP        an image file on your disk
       |
       |  you upload it
       v
  S3 BUCKET          images/photo.png
       |
       |  you record its details
       v
  DYNAMODB           name, size, type, who uploaded it, when
       |
       |  you launch a web server that reads both
       v
  EC2 INSTANCE       downloads the image from S3
                     reads the details from DynamoDB
                     builds a web page showing them
       |
       v
  YOUR BROWSER       http://<public-ip>          <-- you see your picture
```

**The one new idea**

The web server you launch has no AWS keys on it. Not in a file, not in the boot script.

It is allowed to read S3 and DynamoDB because of a role attached to it when you launch it — one extra parameter in run_instances. That is how real AWS servers get their permissions.

## What you are given

Two things are provided so you can spend your time on the Boto3 code:

- `user_data.sh` — the complete boot script the server runs. You do not write or edit it. You load it in Python, replace five placeholders, and pass it to run_instances.
- **The security group snippet** on page 4 . It opens port 80 so your browser can reach the server.

Everything else is TP 1, 2, 3 and 4 code you have already written.

### The five placeholders in user_data.sh

```python
with open("user_data.sh") as f:
    script = f.read()

script = (script
          .replace("__BUCKET__",    BUCKET)
          .replace("__TABLE__",     TABLE_NAME)
          .replace("__REGION__",    "us-east-1")
          .replace("__IMAGE_KEY__", "images/photo.png")   # the S3 key
          .replace("__IMAGE_ID__",  "photo.png"))         # the file name
```

### Names — use these exactly

```text
Bucket      <yourname>-gallery-2026      e.g.  youssef-gallery-2026
Table       <yourname>_Images             e.g.  youssef_Images
Image key   images/<your file name>
Partition key for the table:  image_id   (String)
```

## Part 0 — Connect to AWS

### Task 0.1 — Who am I?

Print your account ID, your ARN and your region. Read the region from a Session rather than typing "us-east-1" as a string.

### Task 0.2 — Do not crash

Catch `NoCredentialsError` and `ClientError` so the user never sees a traceback. Print the error `Code` and a message a person can read, with a special case for `ExpiredToken`.

## Part 1 — Put the image in S3

Use any .png or .jpg file you have. If you do not have one, take a screenshot and use that.

### Task 1.1 — Create the bucket

Create it in us-east-1. Running your script a second time must not crash: handle BucketAlreadyOwnedByYou and BucketAlreadyExists with different messages.

### Task 1.2 — Upload the image

Upload it to the key `images/<your file name>`. You must also set the content type:

```python
s3.upload_file(
    path, BUCKET, key,
    ExtraArgs={"ContentType": "image/png"},    # or image/jpeg
)
```

**Why ContentType matters here**

Without it S3 labels your file binary/octet-stream, and the browser downloads it instead of showing it on the page.

Your gallery will appear broken and the cause will not be obvious. 4 of the 12 marks are for this line.

Better: let Python work it out with mimetypes.guess_type(path).

### Task 1.3 — List the bucket

Print every object with its size, using a paginator as in TP 2.

## Part 2 — Record the details in DynamoDB

The web server will read these values back and print them on the page, so the attribute names must match exactly.

### Task 2.1 — Create the table

```text
Table name      <yourname>_Images
Partition key   image_id   (String)
Billing mode    PAY_PER_REQUEST
```

Wait until the table is ACTIVE before writing to it. A table that already exists must not crash your script.

### Task 2.2 — Save the metadata

Write one item. These five attribute names are read by the boot script, so spell them exactly:

```text
image_id          "photo.png"          <- the partition key
file_size_bytes   the size in bytes, as a number
content_type      "image/png"
uploaded_by       your name
uploaded_at       the current time, ISO format
```

You may add any other attributes you like.

### Task 2.3 — Read it back

Fetch the item by its key and print every attribute. Asking for an image_id that does not exist must print a message, not raise KeyError.

## Part 3 — Launch the web server

### Task 3.1 — Open port 80

Copy this as it stands. A web server nobody can reach is not a web server.

```python
def create_security_group():
    response = ec2.create_security_group(
        GroupName=SG_NAME,
        Description="Image gallery web server - port 80",
    )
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
```

### Task 3.2 — Find the AMI

Look the current Amazon Linux 2023 AMI up from SSM, as in TP 3. A hardcoded `ami-...` scores zero for this task.

### Task 3.3 — Launch it

One t3.micro. Each item below is marked separately:

- `IamInstanceProfile={"Name": "LabInstanceProfile"}` — 4 marks. This is what lets the server read S3 and DynamoDB. Without it the page will be empty.
- `UserData=script` — 4 marks. The loaded boot script with your five placeholders replaced. Pass it as a plain string; Boto3 encodes it for you.
- `SecurityGroupIds=[sg_id]` — 3 marks.
- `KeyName="vockey"` and `InstanceType="t3.micro"` — 2 marks.
- Tagged at launch with `Name` and `Owner` = your name — 2 marks.

### Task 3.4 — Wait, then print the address

Use the `instance_running` waiter from TP 3, then print the public IP as a clickable address:

```python
print(f"Open this in your browser:  http://{ip}")
```

No time.sleep anywhere in your file.

## Part 4 — See it work, then clean up

### Task 4.1 — Open your gallery

Open the address in a browser and take a screenshot of the page showing your image and its details. Save it as gallery.png and submit it.

### Task 4.2 — Destroy everything

Write a cleanup function. The order matters — the security group cannot be deleted while the instance is still using it.

- [ ] Terminate the instance, and wait until it is genuinely terminated.
- [ ] Delete the security group.
- [ ] Empty the bucket (use a paginator), then delete it.
- [ ] Delete the DynamoDB table.
