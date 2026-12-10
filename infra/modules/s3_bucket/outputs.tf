output "bucket_name" {
  value = aws_s3_bucket.this.bucket
}

output "bucket_arn" {
  description = "ARN of the bucket, for IAM policies"
  value       = aws_s3_bucket.this.arn
}