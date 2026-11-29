#!/usr/bin/env bash
# One-command deploy. Needs: AWS CLI v2 + AWS SAM CLI, signed in (aws login, or aws configure).
# Usage: ./scripts/deploy.sh [stack-name] [region]
# See AWS_SETUP.md for the full first-time setup.
set -euo pipefail
STACK="${1:-satark-ai}"
REGION="${2:-us-east-1}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

say()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
fail() { printf '\n\033[1;31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

# ---------- preflight checks ----------
say "Checking tools"
command -v aws >/dev/null || fail "AWS CLI not found. See AWS_SETUP.md, step 4."
command -v sam >/dev/null || fail "AWS SAM CLI not found. See AWS_SETUP.md, step 4."
echo "$(aws --version 2>&1 | cut -d' ' -f1) | $(sam --version)"

say "Checking you are signed in to AWS"
IDENTITY="$(aws sts get-caller-identity --query Arn --output text 2>/dev/null)" \
  || fail "Not signed in, or the session expired. Run: aws login   (or aws configure). See AWS_SETUP.md, step 5."
echo "Signed in as: $IDENTITY"
case "$IDENTITY" in *":root") echo "Warning: you are using the root user. An IAM user is safer (AWS_SETUP.md, step 3)." ;; esac

# SAM CLI may not understand 'aws login' sessions yet, so hand it plain temporary credentials.
if CREDS="$(aws configure export-credentials --format env 2>/dev/null)"; then
  eval "$CREDS"
fi
export AWS_DEFAULT_REGION="$REGION" AWS_REGION="$REGION"

# ---------- build and deploy ----------
# A first deploy that failed leaves the stack in ROLLBACK_COMPLETE, which can't be updated.
STATUS="$(aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" \
  --query 'Stacks[0].StackStatus' --output text 2>/dev/null || echo NONE)"
if [ "$STATUS" = "ROLLBACK_COMPLETE" ] || [ "$STATUS" = "ROLLBACK_FAILED" ]; then
  say "Previous first deploy failed ($STATUS); deleting it so we can start clean"
  sam delete --stack-name "$STACK" --region "$REGION" --no-prompts
fi

# CloudFront needs a verified account. Default: off, and the Lambda serves the website itself.
USE_CDN="${USE_CLOUDFRONT:-false}"

# The backend has no third-party packages (boto3 is built into Lambda), so no
# "sam build" is needed: sam deploy zips backend/src/ and uploads it as-is.
# That means no Python 3.12 or Docker is required on your laptop.
say "Copying the website into the Lambda package"
rm -rf "$ROOT/backend/src/web"
cp -r "$ROOT/frontend" "$ROOT/backend/src/web"

say "Deploying ($STACK in $REGION, CloudFront: $USE_CDN)"
cd "$ROOT/backend"
rm -rf .aws-sam   # make sure an old build folder is never deployed by mistake
sam deploy --template-file template.yaml --stack-name "$STACK" --region "$REGION" --resolve-s3 \
  --capabilities CAPABILITY_IAM --no-confirm-changeset --no-fail-on-empty-changeset \
  --parameter-overrides "UseCloudFront=$USE_CDN"

out() { aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
URL="$(out WebsiteUrl)"

if [ "$USE_CDN" = "true" ]; then
  BUCKET="$(out WebBucketName)"; DIST="$(out DistributionId)"
  say "Uploading website to s3://$BUCKET"
  aws s3 sync "$ROOT/frontend" "s3://$BUCKET" --delete --region "$REGION"
  aws cloudfront create-invalidation --distribution-id "$DIST" --paths "/*" >/dev/null
fi

say "Done"
echo "Live URL:     $URL"
echo "Health check: $URL/api/health"
echo "Smoke test:   python3 scripts/smoke_test.py $URL"
[ "$USE_CDN" = "true" ] && echo "(On the very first deploy, CloudFront can take 5-15 minutes before the URL works.)"
exit 0
