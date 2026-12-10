resource "aws_s3_account_public_access_block" "this" {
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
data "aws_caller_identity" "current" {}

module "bronze" {
  source      = "../../modules/s3_bucket"
  bucket_name = "${var.project}-bronze-${data.aws_caller_identity.current.account_id}"

}