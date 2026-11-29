#!/usr/bin/env bash
# Delete everything SatarkAI created in AWS, so nothing keeps costing money.
# Run only AFTER the hackathon is fully over (results announced).
# Usage: ./scripts/cleanup.sh [stack-name] [region]
set -euo pipefail
STACK="${1:-satark-ai}"
REGION="${2:-us-east-1}"

if CREDS="$(aws configure export-credentials --format env 2>/dev/null)"; then eval "$CREDS"; fi

read -r -p "This deletes the live site, API and data for stack '$STACK' in $REGION. Type the stack name to confirm: " ans
[ "$ans" = "$STACK" ] || { echo "Cancelled."; exit 1; }

BUCKET="$(aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='WebBucketName'].OutputValue" --output text 2>/dev/null || true)"
if [ -n "$BUCKET" ] && [ "$BUCKET" != "None" ]; then
  echo "Emptying s3://$BUCKET (a bucket must be empty before it can be deleted)"
  aws s3 rm "s3://$BUCKET" --recursive --region "$REGION"
fi

echo "Deleting stack $STACK (CloudFront takes 10-20 minutes to delete)"
sam delete --stack-name "$STACK" --region "$REGION" --no-prompts
echo "Done. Also delete any IAM access keys you created (AWS_SETUP.md, step 9)."
