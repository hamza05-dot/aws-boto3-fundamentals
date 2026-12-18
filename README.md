# AWS Boto3 Fundamentals

Hands-on labs for automating AWS with Python and **Boto3**, done in the AWS Academy Learner Lab.
Each lab builds a small menu-driven tool on one AWS service.

**Author:** Hamza Arfaoui, cloud engineering student at Tek-Up University

## Repository layout

| Folder | Content |
|---|---|
| [`cour/`](cour/) | Course slides S1 to S4 in Markdown (Boto3 basics, S3, EC2, DynamoDB) |
| [`TP/`](TP/) | Lab statements in Markdown, challenge solution, demo scripts, Lambda TP0 |
| [`lab0/`](lab0/) | Learner Lab setup: check credentials, deploy a first Lambda function |
| [`lab1/`](lab1/) | AWS Resource Explorer (identity, region, buckets, instances) |
| [`lab2/`](lab2/) | S3 File Manager |
| [`lab3/`](lab3/) | EC2 Manager (launch, control, tag, clean up instances) |
| [`lab4/`](lab4/) | DynamoDB Student Manager (CRUD, Query vs Scan) |
| [`Test/`](Test/) | Image Gallery test: S3 + DynamoDB + EC2 web server |

## Requirements

- Python 3.10 or newer
- An AWS Academy Learner Lab session (region `us-east-1`)
- The `boto3` package

```bash
python3 -m venv venv
source venv/bin/activate
pip install boto3          # or: pip install -r requirements.txt
```

## AWS credentials

Learner Lab credentials **expire when the session ends** (4 hours). Each session:

1. Start the lab and open **AWS Details**, then **Show** the AWS CLI credentials.
2. Paste them into `~/.aws/credentials` under `[default]`. The session token is part of it.
3. Set the region in `~/.aws/config`:
   ```ini
   [default]
   region = us-east-1
   ```
4. Check it works: `python lab0/verif.py`

See [`TP/00_Learner_Lab_Cheat-Sheet.md`](TP/00_Learner_Lab_Cheat-Sheet.md) for the full survival sheet.

> Never commit credentials. `.aws/`, `.env`, `*.pem` and `*.key` must stay out of git.

## Running a lab

Each lab folder has a `main.py` with a text menu. Run it from inside the folder, because the scripts import each other:

```bash
cd lab2
python main.py
```

## Costs and cleanup

EC2 instances, security groups, buckets and tables belong to your lab account. Always terminate or delete what you create:

- Lab 2: menu option 8 (delete bucket)
- Lab 3: menu option 9 (clean up all lab instances), then `SG_clean.py`
- Lab 4: menu option 9 (delete table)
- Test: the script cleans up by itself when you press Enter

## Labs at a glance

| Lab | Service | Main idea |
|---|---|---|
| 0 | STS, Lambda | Credentials and the `LabRole` |
| 1 | STS, S3, EC2 | `client` vs `resource`, regions |
| 2 | S3 | Paginators, error codes, presigned URLs |
| 3 | EC2, SSM | Waiters, tags, no hardcoded AMI |
| 4 | DynamoDB | Conditional writes, `Decimal`, Query vs Scan |
