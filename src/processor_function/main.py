import base64, json, datetime, os
import boto3
import psycopg2

def process_event(event, context):
    data = json.loads(base64.b64decode(event['data']).decode())

    processed = {
        "recordId": data["recordId"],
        "userEmail": data["userEmail"],
        "value": data["value"],
        "processedAt": datetime.datetime.utcnow().isoformat()
    }

    dynamodb = boto3.client(
        "dynamodb",
        endpoint_url=os.environ["DYNAMODB_ENDPOINT"]
    )

    dynamodb.put_item(
        TableName="processed-records",
        Item={
            "recordId": {"S": processed["recordId"]},
            "userEmail": {"S": processed["userEmail"]},
            "value": {"N": str(processed["value"])},
            "processedAt": {"S": processed["processedAt"]}
        }
    )
