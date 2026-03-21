import boto3
import json
import time
import os
from botocore.exceptions import ClientError

QUEUE_NAME = os.environ.get("QUEUE_NAME", "data-processing-queue")
TABLE_NAME = os.environ.get("TABLE_NAME", "processed-records")
REGION = os.environ.get("AWS_REGION", "us-east-1")
ENDPOINT = os.environ.get("AWS_ENDPOINT", "http://localstack:4566")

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

# Get queue URL
queue_url = sqs.get_queue_url(QueueName=QUEUE_NAME)["QueueUrl"]

print("Bridge service started. Waiting for messages...\n")

while True:
    try:
        response = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=10
        )

        messages = response.get("Messages", [])

        for msg in messages:
            try:
                body = msg["Body"]
                data = json.loads(body)

                print("✅ Received:", data)

                # 🔥 Skip invalid S3 test events
                if "recordId" not in data:
                    print("⚠️ Skipping non-data event:", data)
                    sqs.delete_message(
                        QueueUrl=queue_url,
                        ReceiptHandle=msg["ReceiptHandle"]
                    )
                    continue

                # 🔁 Simulated forwarding
                print("🔁 Simulated event forwarding:", data)

                # ✅ Store in DynamoDB (FIXED KEY)
                dynamodb.put_item(
                    TableName=TABLE_NAME,
                    Item={
                        "recordId": {"S": str(data["recordId"])},
                        "userEmail": {"S": data["userEmail"]},
                        "value": {"N": str(data["value"])}
                    }
                )

                print("✅ Stored in DynamoDB")

                # Delete message after success
                sqs.delete_message(
                    QueueUrl=queue_url,
                    ReceiptHandle=msg["ReceiptHandle"]
                )

            except Exception as e:
                print("❌ Error processing message:", e)

    except Exception as e:
        print("❌ Error receiving messages:", e)

    time.sleep(1)