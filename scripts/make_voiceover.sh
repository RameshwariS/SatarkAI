#!/usr/bin/env bash
# Demo voice-over with Amazon Polly GENERATIVE Kajal (Indian English): the most natural, expressive Polly voice.
# Usage:  ./scripts/make_voiceover.sh        -> voiceover/01.mp3 ... 14.mp3 + voiceover.zip
# Needs: AWS CLI signed in (aws login). Generative voices run in us-east-1 / us-west-2 / eu-central-1.
set -u
OUT="voiceover"; rm -rf "$OUT"; mkdir -p "$OUT"

LINES=(
"It starts with free tips... A 'professor'. Hundreds of happy members. Profits — every single day."
"Then, the trap closes in. A fake trading app. Bigger deposits. And a 'tax'... before you can withdraw."
"In 2026, a retired engineer in Pune lost 4.4 crore rupees. Exactly this way."
"Last year, 77 percent of the money Indians lost to fraud went to fake investment schemes. And spam filters? They can't read a group chat."
"So... what if someone warned you, right here? This is Satark A.I."
"Got a message like this? Just add the screenshot to Satark A.I. It's free, and there's no login."
"In seconds — high risk. It shows which stage of the scam you're in, and what they'll most likely do next... so you can stop, before the next payment."
"It highlights the exact words that are red flags. Real SEBI-registered brokers collect money only through 'at valid' UPI IDs. This one? Isn't."
"It speaks your language — ten of them. It reads the result aloud, for parents who find reading hard. And one tap warns the whole family on WhatsApp."
"And a genuine SIP reminder? Low risk. It doesn't cry wolf."
"Already paid? The first hour matters most. Satark A.I. tells you to call 1930, right away — and drafts your cyber-crime complaint, with the amount, transaction ID and UPI ID filled in from your screenshots."
"Under the hood, it's fully serverless on AWS. API Gateway and Lambda run the app. Textract reads the screenshots. Translate and Polly explain it in your language. DynamoDB keeps only anonymous counts — nothing personal. And Amazon Bedrock is built in, to read the scam's stage with A.I."
"Anyone with a phone and savings... is a target."
"Satark A.I. Check before you invest."
)

ok=0
for i in "${!LINES[@]}"; do
  n=$(printf "%02d" $((i+1)))
  for region in us-east-1 us-west-2 eu-central-1; do
    if aws polly synthesize-speech --region "$region" --engine generative --voice-id Kajal \
         --language-code en-IN --text "${LINES[$i]}" \
         --output-format mp3 --sample-rate 24000 "$OUT/$n.mp3" >/dev/null 2>"$OUT/err.txt"; then
      echo "✓ $n.mp3 ($region)"; ok=$((ok+1)); break
    fi
  done
  [ -s "$OUT/$n.mp3" ] || { echo "✗ $n failed:"; cat "$OUT/err.txt"; }
done
rm -f "$OUT/err.txt"
echo; echo "$ok of ${#LINES[@]} lines made in ./$OUT"
[ "$ok" -eq "${#LINES[@]}" ] && (rm -f voiceover.zip; cd "$OUT" && zip -q ../voiceover.zip *.mp3) && echo "Send me: voiceover.zip"
