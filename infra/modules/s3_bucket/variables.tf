variable "bucket_name" {
  description = "Globally unique bucket name"
  type        = string
}

variable "noncurrent_version_days" {
  description = "How long to keep noncurrent (old) object versions before deleting them"
  type        = number
  default     = 90

  validation {
    condition     = var.noncurrent_version_days >= 1
    error_message = "noncurrent_version_days must be at least 1"
  }
}