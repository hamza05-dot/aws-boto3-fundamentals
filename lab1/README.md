# Lab 1: AWS Resource Explorer

A small tool that shows who you are and what exists in your account.

Instructions: [`01_Lab1_AWS_Resource_Explorer.md`](01_Lab1_AWS_Resource_Explorer.md)

| File | Role |
|---|---|
| `main.py` | Menu with six functions: `show_identity`, `show_region`, `list_buckets_with_client`, `list_buckets_with_resource`, `list_instances`, `list_regions` |
| `test.py` | Test version of the same script |

## What it shows

- The `client` and `resource` interfaces return the same buckets in two different shapes.
- Identity (account, user ID, ARN) and region come from STS and a `Session`.
- Listing EC2 instances and the regions available to the account.

## Run

```bash
python main.py
```

Read-only: this lab creates nothing, so there is nothing to clean up.
