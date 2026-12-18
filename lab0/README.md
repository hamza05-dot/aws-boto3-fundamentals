# Lab 0: Learner Lab setup

Check that your credentials work and deploy a first Lambda function.

| File | Role |
|---|---|
| [`00_Learner_Lab_Cheat-Sheet.md`](00_Learner_Lab_Cheat-Sheet.md) | Survival sheet for the AWS Academy Learner Lab |
| `verif.py` | Prints the result of `sts.get_caller_identity()` and the active region |
| `lambdaRole.py` | Builds the `LabRole` ARN from your account ID and creates the Lambda function `lab0-function` |

## Run

```bash
python verif.py          # should print your Account, UserId and Arn
python lambdaRole.py     # creates the function
```

If `verif.py` fails with `ExpiredToken` or `NoCredentialsError`, renew your credentials (see the root README).

## Cleanup

Delete the Lambda function when you are done (see the cheat-sheet).
