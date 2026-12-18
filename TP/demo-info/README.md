# Demo scripts (course support)

Short scripts used in class to show how boto3 works. They are not graded labs.

| File | What it shows |
|---|---|
| `demo_config.py` | Shared settings (`BUCKET`, `REGION`) and the `banner()` / `step()` print helpers used by the demos. |
| `clientvsresource.py` | `boto3.resource` holds a `client` inside (`resource.meta.client`), both send the same HTTP request, and they return the same data in two shapes. |
| `paginator.py` | Reads botocore's pagination rules for `ListObjectsV2` and shows why you should use a paginator instead of writing the token loop yourself. |

Run from this folder (they import `demo_config`) with valid Learner Lab credentials: `python clientvsresource.py`.
