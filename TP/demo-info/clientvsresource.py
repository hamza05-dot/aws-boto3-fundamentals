

import boto3

from demo_config import BUCKET, REGION, banner, step

print("The resource is holding a client")

client = boto3.client("s3", region_name=REGION)
resource = boto3.resource("s3", region_name=REGION)

print(f"  boto3.client('s3')            -> {type(client)}")
print(f"  boto3.resource('s3').meta.client -> {type(resource.meta.client)}")
print(f"\n  same class? {type(client) is type(resource.meta.client)}")

print( "Capture the URL each one sends")

urls = {}

def capture(label):
    def handler(request, **kwargs):
        urls.setdefault(label, request.url)
    return handler


client.meta.events.register("before-send.s3.ListBuckets", capture("client"))
resource.meta.client.meta.events.register("before-send.s3.ListBuckets",
                                          capture("resource"))

# the client way
response = client.list_buckets()
names_from_client = [b["Name"] for b in response["Buckets"]]

# the resource way
names_from_resource = [b.name for b in resource.buckets.all()]

print(f"  client   sent : {urls['client']}")
print(f"  resource sent : {urls['resource']}")
print(f"\n  identical URL? {urls['client'] == urls['resource']}")

print("And the same answer, in two shapes")

print(f"  client   : {names_from_client[:3]}")
print(f"  resource : {names_from_resource[:3]}")
print(f"\n  same names? {names_from_client == names_from_resource}")