resource "aws_s3_bucket" "this" {
  bucket = var.bucket_name

  #checkov:skip=CKV_AWS_18: Single-operator project; access restricted by IAM roles, and versioning preserves change history.
  #checkov:skip=CKV2_AWS_62: No downstream consumers for one-person project; can revisit if alerting needs to be enabled.
  #checkov:skip=CKV_AWS_144: Single-region project; data is rebuildable by re-running ingestion, so cross-region replication isn't justified.
  #checkov:skip=CKV_AWS_145: SSE-S3 encryption at rest is sufficient; KMS key adds little value for non-customer data


}

resource "aws_s3_bucket_lifecycle_configuration" "this" {
  bucket = aws_s3_bucket.this.id

  rule {
    id     = "housekeeping"
    status = "Enabled"

    filter {} # empty means apply to every object in bucket

    noncurrent_version_expiration {
      noncurrent_days = var.noncurrent_version_days
    }
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.this.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "this" {
  bucket = aws_s3_bucket.this.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "this" {
  bucket                  = aws_s3_bucket.this.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}