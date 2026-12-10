# The Census API key parameter is created and set manually (see docs/setup.md),
# NOT managed by Terraform: a managed SSM parameter is read back into state on
# every refresh, which would put the decrypted key in the state file.
locals {
  census_api_key_parameter_name = "/${var.project}/${var.environment}/census-api-key"
}