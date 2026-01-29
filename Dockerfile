FROM python:3.10-slim

WORKDIR /app

COPY src/bridge/bridge.py .

RUN pip install boto3 google-cloud-pubsub

CMD ["python", "bridge.py"]
