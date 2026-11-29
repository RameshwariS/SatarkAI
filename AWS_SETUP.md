# AWS setup on Linux: from zero to a live SatarkAI URL

Written for **Ubuntu / Debian** (commands for other distros are noted where they differ). Allow about **1.5–2 hours** the first time; most of it is waiting for AWS.

At the end you will have:
- a safe AWS account (MFA on, budget alert set, a non-root user for daily work),
- the AWS CLI and SAM CLI working on your laptop (no Docker needed),
- SatarkAI live at a `https://dxxxxxxxx.cloudfront.net` URL that passes the smoke test.

> **Region:** use **US East (N. Virginia) – `us-east-1`** for everything. All the AI services SatarkAI uses are there. Check the region name at the top-right of the AWS console every time you open it.

---

## Fast path: Free plan + CloudShell (no laptop setup)

New accounts on the **Free plan** are locked to **one region** (shown when you open a service in another region), e.g. Asia Pacific (Sydney) `ap-southeast-2`. SatarkAI works in Sydney as-is: Nova Lite, Textract, Translate and Polly are all available there. Use **CloudShell**, the terminal built into the AWS console, which already has the AWS CLI and SAM CLI and is signed in as you:

1. In the console, make sure the region is your project's region (e.g. Sydney), then click **CloudShell** (bottom-left).
2. **Actions → Upload file** → choose `satark-ai.zip`.
3. Run:
   ```bash
   unzip -q satark-ai.zip && cd satark-ai
   ./scripts/deploy.sh satark-ai ap-southeast-2
   python3 scripts/smoke_test.py <the Live URL it prints>
   ```
If the deploy fails with "explicit deny in a service control policy", the Free plan is blocking a service; upgrade to the Paid plan (credits still apply) and use `us-east-1`. The full guide below is for deploying from your own laptop.

---

## Step 0. Before you start (5 min)

- **Builder Center + student verification** are separate from the AWS account and needed to *win*. Do them now if you haven't (NEXT_STEPS.md, step 1). Verify by **27 Nov**.
- Use **one** AWS account for the team. Only one person needs to do this guide; teammates can be added later as IAM users (step 3).
- Have your phone ready for MFA (Google Authenticator, Microsoft Authenticator or similar).

---

## Step 1. Create the AWS account (15 min)

1. Go to **https://aws.amazon.com/** → **Create an AWS account**. You can sign in with the same Builder ID you used for Builder Center.
2. Enter an email you'll keep (a personal one, not one that expires after college) and an account name like `satark-ai`.
3. When asked for a plan, choose the **Free plan**. You get $100 in credits at sign-up and can earn up to $100 more by trying services (one of the activities is using Bedrock, which you'll do in step 6).
4. Finish phone verification. The account can take a few minutes to activate; you'll get an email.

## Step 2. Lock down the root user + budget alert (10 min)

The email + password you just used is the **root user**: it can do anything, including close the account. Protect it, then stop using it for daily work.

**Turn on MFA:**
1. Sign in to **https://console.aws.amazon.com/** as root.
2. Top-right, click your account name → **Security credentials**.
3. **Multi-factor authentication (MFA)** → **Assign MFA device** → name it (e.g. `phone`) → **Authenticator app** → scan the QR code → enter two codes in a row → **Add MFA**.

**Set a budget alert:**
1. Search bar → **Billing and Cost Management** → left menu **Budgets** → **Create budget**.
2. **Use a template** → **Monthly cost budget** → amount **$10** → your email → **Create budget**.
3. While you're there, open **Credits** (or **Free Tier**) in the left menu to see your credit balance. Check it once a week.

## Step 3. Create an IAM user for daily work (10 min)

1. Search bar → **IAM** → left menu **Users** → **Create user**.
2. **User name:** `satark-dev`. Tick **Provide user access to the AWS Management Console** → choose **I want to create an IAM user** → **Custom password** → set a strong one → untick "must create a new password" (optional) → **Next**.
3. **Permissions options:** **Attach policies directly** → search and tick **AdministratorAccess** → **Next** → **Create user**.
   *For a short hackathon, admin on a dedicated account is the practical choice. The deployed app itself gets only the narrow permissions in `backend/template.yaml`.*
4. On the success page, **copy the "Console sign-in URL"** (looks like `https://123456789012.signin.aws.amazon.com/console`) and save it with the username and password.
5. Open that URL in your browser, sign in as `satark-dev`, and set up **MFA for this user too** (same steps as step 2, from the user's own Security credentials page).

From now on, sign in as `satark-dev`, not root.

## Step 4. Install the tools on your laptop (20 min)

### 4a. Basics
```bash
sudo apt update
sudo apt install -y curl unzip git python3 python3-venv python3-pip ffmpeg
```
(Fedora: `sudo dnf install -y curl unzip git python3 python3-pip ffmpeg`)

### 4b. AWS CLI v2 (needs 2.32.0 or newer for `aws login`)
```bash
cd /tmp
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip -q awscliv2.zip
sudo ./aws/install            # already installed? use: sudo ./aws/install --update
aws --version                 # aws-cli/2.32.x or newer
```
On an ARM laptop, use `awscli-exe-linux-aarch64.zip` instead. Don't use `sudo apt install awscli`: that's an old v1.

### 4c. Python version
```bash
python3 --version     # 3.10 or newer is fine
```
You **don't** need Python 3.12 or Docker. The Lambda runs Python 3.12 in AWS, but SatarkAI's backend has no extra packages, so `deploy.sh` uploads the code directly without a local build step.

### 4d. AWS SAM CLI
```bash
cd /tmp
curl -L https://github.com/aws/aws-sam-cli/releases/latest/download/aws-sam-cli-linux-x86_64.zip -o aws-sam-cli-linux-x86_64.zip
unzip -q aws-sam-cli-linux-x86_64.zip -d sam-installation
sudo ./sam-installation/install
sam --version                 # SAM CLI, 1.x
```
(ARM laptop: `aws-sam-cli-linux-arm64.zip`.)

### 4e. Project setup and Python packages
Ubuntu 23.04+ blocks `pip install` outside a virtual environment, so use one:
```bash
cd ~ && unzip satark-ai.zip && cd satark-ai
python3 -m venv .venv
source .venv/bin/activate              # run this again in every new terminal
pip install pytest boto3 playwright
python -m playwright install --with-deps chromium   # for the PDFs and the intro video
cd backend && python -m pytest -q && cd ..          # expect: 26 passed
```

## Step 5. Sign the CLI in to AWS (5 min)

**Recommended: `aws login` (no access keys stored on your laptop)**
```bash
aws login
```
- If asked for a region, enter `us-east-1`.
- A browser tab opens. Sign in **as `satark-dev`** using the Console sign-in URL from step 3 (or pick your already-open session).
- Back in the terminal, check it worked:
```bash
aws sts get-caller-identity       # should show .../user/satark-dev
```
The session is temporary. When a command later says the token **expired**, just run `aws login` again.

<details>
<summary><b>Fallback: access keys</b> (only if <code>aws login</code> doesn't work for you)</summary>

1. Console (as `satark-dev`) → **IAM** → **Users** → `satark-dev` → **Security credentials** tab → **Create access key**.
2. Use case **Command Line Interface (CLI)** → tick the confirmation → **Next** → **Create access key**.
3. Copy both keys now (the secret is shown only once). Never put them in code, screenshots, the repo or the demo video.
4. Run:
   ```bash
   aws configure
   # AWS Access Key ID:     <paste>
   # AWS Secret Access Key: <paste>
   # Default region name:   us-east-1
   # Default output format: json
   aws sts get-caller-identity
   ```
5. Delete the key after the hackathon (step 9).
</details>

## Step 6. Check Bedrock works on your account (10 min)

Do this **before** deploying. If the AI model doesn't answer, nothing else matters.

1. Console, region **us-east-1** → search **Amazon Bedrock** → left menu **Playground** (or **Chat / Text playground**).
2. **Select model** → **Amazon** → **Nova Lite** → type `hello` → **Run**.
3. **It replies** → go to step 7. (This also counts toward the Free Tier credit activities.)
4. **Error** mentioning access, quota, "0 TPM" or "not available on your plan": go to **Billing and Cost Management → upgrade to the Paid plan**. Your credits still apply, and the $10 budget alert keeps you safe. Then try again. If it still fails, see the troubleshooting table.

Also from the terminal:
```bash
aws bedrock-runtime converse --region us-east-1 --model-id amazon.nova-lite-v1:0 \
  --messages '[{"role":"user","content":[{"text":"Say OK"}]}]' --query 'output.message.content[0].text'
```

## Step 7. Deploy SatarkAI (15 min, plus CloudFront wait)

```bash
cd ~/satark-ai
source .venv/bin/activate
./scripts/deploy.sh satark-ai us-east-1
```
The script checks your tools and sign-in first and tells you exactly what's missing. When it finishes it prints:
```
Live URL:     https://dxxxxxxxxxx.cloudfront.net
```
**Save that URL**: it's your live prototype for the submission.

The **first** deploy creates a CloudFront distribution, which takes **5–15 minutes** to go live. If the URL shows an error at first, wait and refresh.

## Step 8. Check everything works (5 min)

```bash
python3 scripts/smoke_test.py https://dxxxxxxxxxx.cloudfront.net
```
You want every line to say `PASS` and `ALL GOOD` at the end. It checks the website, the API, Bedrock, Textract (with a sample screenshot), Translate, Polly and DynamoDB.

Then by hand:
- Open the URL on your **phone** over mobile data. Try an example in English, Hindi and Marathi.
- Android: Chrome menu → **Install app**, then share a WhatsApp screenshot to SatarkAI.

**Changed some code later?** Just run `./scripts/deploy.sh` again. It updates in place and keeps the same URL.

## Step 9. After the hackathon: clean up

Keep everything running **until results are announced** (Demo Day is 17 Dec). After that:
```bash
./scripts/cleanup.sh satark-ai us-east-1
```
It empties the web bucket and deletes the whole stack (the site, API, Lambda, DynamoDB table and CloudFront). Then, in the console:
- **IAM → Users → satark-dev → Security credentials:** delete any access keys you created.
- **Billing → Bills:** check that the following month shows no new charges.

---

## Troubleshooting

| You see | What it means | Fix |
| --- | --- | --- |
| `aws: command not found` / `sam: command not found` | Installer didn't put it on your PATH | Open a new terminal; check `ls /usr/local/bin/aws /usr/local/bin/sam`; rerun step 4b/4d |
| `aws: error: argument command: Invalid choice ... login` | AWS CLI older than 2.32 | Update: `sudo ./aws/install --update` (step 4b) |
| `Not signed in, or the session expired` (from deploy.sh) or `ExpiredToken` | `aws login` session ran out | `aws login` again |
| `Binary validation failed for python ... python3.12` | You ran `sam build` by hand | Not needed: use `./scripts/deploy.sh`, which skips the build step |
| `externally-managed-environment` from pip | Ubuntu blocks system-wide pip | Use the venv in step 4e: `source .venv/bin/activate` |
| Deploy fails with `ROLLBACK_COMPLETE` or `ROLLBACK_FAILED` | First deploy failed half-way; the stack is stuck | Read the first red error in the output (or CloudFormation console → stack → Events), fix it, then `sam delete --stack-name satark-ai --region us-east-1` and deploy again |
| An error mentioning the Free plan, "not supported for your account plan" or "SubscriptionRequired" | Free plan can't use that service | Upgrade to the Paid plan (credits still apply) |
| Website shows `AccessDenied` / 403 right after the first deploy | CloudFront still spreading worldwide | Wait 10–15 minutes; run `deploy.sh` again if it persists |
| Smoke test: "Bedrock used: FAIL" | Model access, region or quota | Step 6; keep everything in us-east-1. Then read the Lambda log (below) |
| Smoke test: any other FAIL, or the app shows "Something went wrong" | A real error in the Lambda | See "Reading the logs" below, and send the error to whoever is fixing the code |

**Reading the logs**
```bash
sam logs --stack-name satark-ai --region us-east-1 --tail
```
Then use the app or run the smoke test in another terminal and watch the errors appear. In the console the same logs are at **CloudWatch → Log groups → /aws/lambda/satark-ai-ApiFunction-…**.

## What this costs
Compute, storage and the CDN fit inside AWS's free usage at hackathon scale. Bedrock, Textract, Translate and Polly are charged per use from your credits; hundreds of test checks should cost a few dollars. The $10 budget alert emails you long before credits run low. Free Tier credits are only valid for a limited time after sign-up, so check the **Credits** page for the expiry date.
