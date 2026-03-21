resource "aws_s3_bucket" "bucket" {
  bucket = "hybrid-cloud-bucket"
}

resource "aws_sqs_queue" "queue" {
  name = "data-processing-queue"
}

# ✅ Main table
resource "aws_dynamodb_table" "table" {
  name         = "processed-records"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "recordId"

  attribute {
    name = "recordId"
    type = "S"
  }
}

# ✅ Analytics table (second layer)
resource "aws_dynamodb_table" "analytics_table" {
  name         = "analytics-records"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "recordId"

  attribute {
    name = "recordId"
    type = "S"
  }
}

# 🔥 FIXED: Proper SQS policy for S3
resource "aws_sqs_queue_policy" "queue_policy" {
  queue_url = aws_sqs_queue.queue.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "Allow-S3-SendMessage"
        Effect    = "Allow"
        Principal = "*"
        Action    = "sqs:SendMessage"
        Resource  = aws_sqs_queue.queue.arn
        Condition = {
          ArnEquals = {
            "aws:SourceArn" = aws_s3_bucket.bucket.arn
          }
        }
      }
    ]
  })
}

# 🔥 FIXED: S3 → SQS notification (with proper dependency)
resource "aws_s3_bucket_notification" "bucket_notification" {
  bucket = aws_s3_bucket.bucket.id

  queue {
    id        = "s3-to-sqs"
    queue_arn = aws_sqs_queue.queue.arn
    events    = ["s3:ObjectCreated:*"]
  }

  depends_on = [
    aws_sqs_queue.queue,
    aws_sqs_queue_policy.queue_policy
  ]
}