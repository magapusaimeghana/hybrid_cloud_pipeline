import base64
import json
import datetime
import os
import boto3
import psycopg2


def insert_into_sql(processed):
    try:
        conn = psycopg2.connect(
            host=os.environ.get("DB_HOST"),
            database=os.environ.get("DB_NAME"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASS"),
            port=os.environ.get("DB_PORT", "5432")
        )

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO records (recordId, userEmail, value, processedAt)
            VALUES (%s, %s, %s, %s)
            """,
            (
                processed["recordId"],
                processed["userEmail"],
                processed["value"],
                processed["processedAt"]
            )
        )

        conn.commit()
        cursor.close()
        conn.close()

        print("✅ Inserted into Cloud SQL")

    except Exception as e:
        print("❌ SQL ERROR:", e)


def process_event(event, context):
    try:
        # ✅ Decode Pub/Sub message
        decoded = base64.b64decode(event['data']).decode()
        data = json.loads(decoded)

        processed = {
            "recordId": data["recordId"],
            "userEmail": data["userEmail"],
            "value": data["value"],
            "processedAt": datetime.datetime.utcnow().isoformat()
        }

        # 🔥 1. Write to Cloud SQL (NEW)
        insert_into_sql(processed)

        # 🔥 2. Write to DynamoDB (existing)
        dynamodb = boto3.client(
            "dynamodb",
            endpoint_url=os.environ.get("DYNAMODB_ENDPOINT"),
            aws_access_key_id="test",
            aws_secret_access_key="test",
            region_name="us-east-1"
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

        print("✅ Written to DynamoDB")

    except Exception as e:
        print("❌ FUNCTION ERROR:", e)