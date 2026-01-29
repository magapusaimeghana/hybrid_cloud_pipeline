import boto3
import json
import time
import re
from botocore.exceptions import ClientError

QUEUE_NAME = "data-processing-queue"
TABLE_NAME = "processed-records"
REGION = "us-east-1"
ENDPOINT = "http://localstack:4566"

print("Bridge service starting...")

# AWS clients
sqs = boto3.client(
    "sqs",
    region_name=REGION,
    endpoint_url=ENDPOINT,
    aws_access_key_id="test",
    aws_secret_access_key="test",
)

dynamodb = boto3.client(
    "dynamodb",
    region_name=REGION,
    endpoint_url=ENDPOINT,
    aws_access_key_id="test",
    aws_secret_access_key="test",
)

# Ensure SQS queue exists
try:
    queue_url = sqs.get_queue_url(QueueName=QUEUE_NAME)["QueueUrl"]
except ClientError:
    print("Queue not found. Creating queue...")
    queue_url = sqs.create_queue(QueueName=QUEUE_NAME)["QueueUrl"]
    print("Queue created:", queue_url)

# Ensure DynamoDB table exists
try:
    dynamodb.describe_table(TableName=TABLE_NAME)
except ClientError:
    print("Creating DynamoDB table...")
    dynamodb.create_table(
        TableName=TABLE_NAME,
        AttributeDefinitions=[
            {"AttributeName": "id", "AttributeType": "S"}
        ],
        KeySchema=[
            {"AttributeName": "id", "KeyType": "HASH"}
        ],
        BillingMode="PAY_PER_REQUEST"
    )
    time.sleep(2)
    print("DynamoDB table created.")

print("Bridge service started. Waiting for messages...\n")

def normalize_to_json(body: str) -> dict:
    """
    Converts non-JSON like:
    {recordId:xyz-789,userEmail:test@example.com,value:120}

    Into VALID JSON safely.
    """

    # Remove surrounding braces if present
    body = body.strip()
    body = body.lstrip("{").rstrip("}")

    pairs = body.split(",")

    data = {}
    for pair in pairs:
        key, value = pair.split(":", 1)
        key = key.strip()
        value = value.strip()

        # Detect number
        if value.isdigit():
            data[key] = int(value)
        else:
            data[key] = value

    return data

while True:
    response = sqs.receive_message(
        QueueUrl=queue_url,
        MaxNumberOfMessages=1,
        WaitTimeSeconds=10
    )

    messages = response.get("Messages", [])

    for msg in messages:
        body = msg["Body"].strip()

        print("\nRAW MESSAGE BODY:")
        print(body)

        try:
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                data = normalize_to_json(body)

            print("✅ Parsed JSON:", data)

            dynamodb.put_item(
                TableName=TABLE_NAME,
                Item={
                    "id": {"S": str(data["recordId"])},
                    "userEmail": {"S": data["userEmail"]},
                    "value": {"N": str(data["value"])}
                }
            )

            sqs.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=msg["ReceiptHandle"]
            )

            print("✅ Saved record to DynamoDB")

        except Exception as e:
            print("❌ INVALID MESSAGE. SKIPPING.")
            print(e)

            sqs.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=msg["ReceiptHandle"]
            )

    time.sleep(1)
