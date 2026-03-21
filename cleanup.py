import boto3

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:4566",
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name="us-east-1"
)

bucket = "hybrid-cloud-bucket"

# Delete all objects
try:
    objects = s3.list_objects_v2(Bucket=bucket)
    if "Contents" in objects:
        for obj in objects["Contents"]:
            s3.delete_object(Bucket=bucket, Key=obj["Key"])
        print("✅ Bucket emptied")
    else:
        print("✅ Bucket already empty")
except Exception as e:
    print("Bucket not found or already deleted:", e)