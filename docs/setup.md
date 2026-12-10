read -s CENSUS_API_KEY
export CENSUS_API_KEY

aws ssm put-parameter \
  --name "/census-pipeline/dev/census-api-key" \
  --type SecureString \
  --value "$CENSUS_API_KEY" \
  --overwrite

aws ssm get-parameter \
  --name "/census-pipeline/dev/census-api-key" \
  --with-decryption \
  --query Parameter.Value --output text | wc -c