# Lab 3: EC2 Manager

Launch and control real virtual machines from Python, then destroy all of them.

Instructions: [`03_Lab3_EC2_Manager.md`](03_Lab3_EC2_Manager.md)

## Menu (`main.py`)

| Option | Action | Script |
|---|---|---|
| 1 | List instances (paginator) | `list_ec2.py` |
| 2 | Launch an instance (t3.micro, AMI from SSM, tagged at launch) | `create_ec2.py`, `ami_save.py` |
| 3 to 5 | Start, stop, reboot (with waiters) | `ec2_actions.py` |
| 6 | Describe an instance | `describe_ec2.py` |
| 7 | Add tags | `add_tag.py` |
| 8 | Terminate an instance | `ec2_actions.py` |
| 9 | Clean up all lab instances | `clean_ec2.py` |
| 0 | Exit | |

Other files:

| File | Role |
|---|---|
| `select_ec2.py` | Lets the user pick an instance from the list |
| `challenge.py` | Challenge: web server with a security group and User Data (see [`../TP/03_The_EC2_Challenge.md`](../TP/03_The_EC2_Challenge.md)) |
| `SG_clean.py` | Deletes the security groups created by the lab |

## Run

```bash
python main.py
```

## Cleanup

Instances cost money while they run. Always finish with option 9, then run `python SG_clean.py` to remove the security groups.
