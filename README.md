# Hybrid Cloud Data Pipeline (LocalStack + Docker)

## Overview
This project demonstrates a hybrid cloud data pipeline using Docker and LocalStack
to simulate AWS services locally.

The pipeline consists of:
- **Amazon SQS** (message ingestion)
- **Python Bridge Service** (message processing)
- **Amazon DynamoDB** (data storage)

All services run locally using Docker.

---

## Architecture
# Hybrid Cloud Data Pipeline (LocalStack + Docker)

## Overview
This project demonstrates a hybrid cloud data pipeline using Docker and LocalStack
to simulate AWS services locally.

The pipeline consists of:
- **Amazon SQS** (message ingestion)
- **Python Bridge Service** (message processing)
- **Amazon DynamoDB** (data storage)

All services run locally using Docker.

---

## Architecture
bash
```
    Producer → SQS → Bridge Service → DynamoDB
```

---

## Technologies Used
- Docker & Docker Compose
- LocalStack
- Python (boto3)
- Amazon SQS (simulated)
- Amazon DynamoDB (simulated)

---

## How It Works
1. A message is sent to an SQS queue.
2. The bridge service polls SQS for messages.
3. Messages are validated and normalized.
4. Processed records are stored in DynamoDB.

---

## Running the Project

### Start services
```bash
docker compose up -d
```

### Send a test message

```bash
docker exec -it localstack_main awslocal sqs send-message \
  --queue-url http://localhost:4566/000000000000/data-processing-queue \
  --message-body '{"recordId":"xyz-789","userEmail":"test@example.com","value":120}'
```

### Verify DynamoDB
```bash
docker exec -it localstack_main awslocal dynamodb scan \
  --table-name processed-records \
  --endpoint-url http://localhost:4566
```
### Sample Output
```bash
{
  "id": "xyz-789",
  "userEmail": "test@example.com",
  "value": 120
}
```
## Notes

- LocalStack simulates AWS services locally.

- No real AWS credentials are required.

- This project is suitable for learning, labs, and demos.