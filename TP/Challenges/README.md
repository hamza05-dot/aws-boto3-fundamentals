# EC2 Challenge — "Hello from the Cloud"

Statement: [`../03_The_EC2_Challenge.md`](../03_The_EC2_Challenge.md)

`challengeSolution.py` is the reference solution (instructor version). It adds a **Deploy Web Server** option to the Lab 3 EC2 Manager and upgrades the cleanup option.

| Part of the challenge | Function in the solution |
|---|---|
| Step 1 — security group `boto3-lab-web` (port 80), tagged `CreatedBy=boto3-lab` | `get_or_create_web_security_group()` (reuses the group if it already exists: stretch 1) |
| Step 2 — User Data script (Apache + student name + hostname) | `build_user_data(student_name)` |
| Launch, two waiters (`instance_running`, `instance_status_ok`), print the URL | `deploy_web_server()` |
| Bonus — HTTP check with `urllib.request` | `check_http(url)` |
| Cleanup also deletes the tagged security groups | `cleanup_lab()` and `delete_security_group_with_retry()` |
| Stretch — cost estimate from `LaunchTime` | `cost_estimate()` |

The file is a fragment meant to be merged into the Lab 3 code: it expects an `ec2` client to exist (it is not defined in the file).
