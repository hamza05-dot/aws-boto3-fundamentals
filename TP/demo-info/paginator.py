
import gzip
import json
import os

import boto3
import botocore

from demo_config import BUCKET, REGION, banner, step

s3 = boto3.client("s3", region_name=REGION)

path = os.path.join(os.path.dirname(botocore.__file__),
                    "data", "s3", "2006-03-01", "paginators-1.json")
raw = gzip.open(path + ".gz").read() if not os.path.exists(path) else open(path, "rb").read()
rules = json.loads(raw)["pagination"]

print(f"  {path}\n")
print("  ListObjectsV2:")
for key, value in rules["ListObjectsV2"].items():
    print(f"    {key:<14}: {value}")

print( "Why you should NOT write this loop yourself")

print("  Every operation names its token differently:\n")
for name in ("ListObjectsV2", "ListObjects", "ListObjectVersions", "ListParts"):
    r = rules[name]
    print(f"    {name:<20} in: {r['input_token']}")
    print(f"    {'':<20} out: {r['output_token']}")

print("\n  -> ListObjects (v1) has a FALLBACK expression in it.")
print("  -> ListObjectVersions needs TWO tokens at the same time.")
print("     Your delete_bucket on a versioned bucket goes through that one.")

print("paginate() does not call AWS")
calls = []
s3.meta.events.register("before-send.s3.ListObjectsV2",
                        lambda request, **kw: calls.append(request.url))
paginator = s3.get_paginator("list_objects_v2")
print(f"  get_paginator() done.  HTTP calls so far: {len(calls)}")
pages = paginator.paginate(Bucket=BUCKET,
                           PaginationConfig={"PageSize": 2})

print("the for loop  watch each call happen")
total = 0
for n, page in enumerate(pages, start=1):
    keys = [o["Key"] for o in page.get("Contents", [])]
    total += len(keys)
    token = page.get("NextContinuationToken")

    print(f"\n  page {n}")
    print(f"    HTTP calls now      : {len(calls)}")
    print(f"    keys in this page   : {keys}")
    print(f"    IsTruncated         : {page.get('IsTruncated')}")
    print(f"    NextContinuationToken: {(token or 'none - the loop stops')[:40]}")
