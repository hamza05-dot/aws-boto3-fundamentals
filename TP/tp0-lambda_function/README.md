# TP0 — Deploy a Lambda function with boto3

| File | Role |
|---|---|
| `lambda_function.py` | The function code: `lambda_handler` returns `{"statusCode": 200, "body": "Hello from Lambda!"}`. |
| `script.py` | Zips `lambda_function.py` in memory and calls `create_function` (runtime `python3.13`, handler `lambda_function.lambda_handler`, name `my-first-lambda`). The role ARN is built from your account ID: `arn:aws:iam::<account>:role/LabRole`. |

Run `python script.py` from this folder with valid Learner Lab credentials. Delete the function afterwards (see the cheat-sheet cleanup list).

Note: the original archive also had a `.aws/credentials` file with real temporary credentials. It is left out on purpose. Never commit it.
