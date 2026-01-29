resource "aws_s3_bucket" "bucket" {
  bucket = "hybrid-cloud-bucket"
}

resource "aws_sqs_queue" "queue" {
  name = "data-processing-queue"
}

resource "aws_dynamodb_table" "table" {
  name         = "processed-records"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "recordId"

  attribute {
    name = "recordId"
    type = "S"
  }
}
