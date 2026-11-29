# SatarkAI demo video: recording guide and script

Target: **about 2:45** (hard limit 3:00). Live site: https://z3lkpdvy79.execute-api.ap-southeast-2.amazonaws.com

The brief asks the video to cover: the problem, who it helps, how it works, the impact, and why people should care. The flow below covers all five.

**Honesty rule for the voice-over:** Bedrock isn't enabled on the account yet, so the live results come from the rules engine. Don't say "the AI found this" over the demo. If Bedrock starts working before you record, you can say "rules plus an AI model".

---

## Part A: Get ready (about 20 min)

1. **Check the site works.** On the laptop: `python3 scripts/smoke_test.py https://z3lkpdvy79.execute-api.ap-southeast-2.amazonaws.com`. Everything should pass except "Bedrock used".
2. **Install the app on an Android phone.** Open the live URL in **Chrome** → ⋮ menu → **Install app** (or "Add to Home screen"). Without this, SatarkAI won't appear in WhatsApp's Share menu.
3. **Put the scam screenshots into a WhatsApp chat.** Send `2_payment_request.png`, `3_withdrawal_tax_hindi.png` and `4_payment_receipt.png` (from `screenshots/` in the video kit) to a teammate, or to yourself ("Message yourself" chat). Send them as photos, not documents.
4. **Clean the phone:** Do Not Disturb on, full battery, hide personal chats (use the "Message yourself" chat or a new chat with a teammate), brightness up.
5. **Do one full dry run** of Part B without recording, so you know where every button is and what the result screen says.

## Part B: Record the phone (one clip per shot)

Use the phone's built-in screen recorder (pull down quick settings → **Screen record**, sound **off**; you'll add your voice later). Record each shot as a **separate clip**, so a mistake costs one retake, not everything. Move slowly and pause about 1 second on each result so it's readable.

| Clip | What to do on the phone | Length |
| --- | --- | --- |
| **C1 Share** | In WhatsApp, open `2_payment_request` → Share → **SatarkAI**. Let the app open and check it. | ~10 s |
| **C2 Result** | Hold on the **High risk** card. Scroll slowly to the **stage timeline**, then "What they'll most likely do next". | ~20 s |
| **C3 Red flags** | Scroll to the highlighted message, then **Details we checked** (UPI not `@valid`, the link). | ~12 s |
| **C4 Language** | Switch language to **मराठी** → tap **Listen** (keep 2–3 s of audio) → tap **Send to family on WhatsApp** and show the pre-filled message (don't actually send). | ~18 s |
| **C5 No false alarm** | Go back, tap the **Genuine SIP reminder** sample (or paste it) → check → show **Low risk**. | ~8 s |
| **C6 Already paid** | Choose **I already paid** → share/upload `4_payment_receipt` and `3_withdrawal_tax_hindi` → show the first-hour steps and **Call 1930** → scroll to the **complaint draft** with amount, UTR and UPI ID filled in. | ~25 s |

Tip: If WhatsApp's Share doesn't show SatarkAI, open the app and use the upload button instead. That's fine on video.

For C6 you can record the phone's audio for the Listen part separately, or re-record C4 with sound on if you want the Polly voice audible. (Recommended: sound on for C4 only.)

## Part C: Record your voice

Record the voice-over in one go on the phone's voice recorder, in a quiet room (a closet or under a blanket works well). Hold the phone about 20 cm from your mouth. Speak a bit slower than normal and smile while talking; it sounds warmer. If you stumble, pause 2 seconds and repeat the sentence. You'll cut the bad take in the editor.

## The script

| Time | On screen | Say this |
| --- | --- | --- |
| 0:00–0:03 | Intro video starts (phone buzz) | *(silent: let the sound grab attention)* |
| 0:03–0:09 | Intro: WhatsApp group, profits | "It starts with free tips. A 'professor', hundreds of happy members, profits every single day." |
| 0:09–0:16 | Intro: stages light up, money climbs | "Then the trap closes in. A fake trading app. Bigger deposits. A 'tax' before you can withdraw." |
| 0:16–0:19 | Intro: "Gone" hit, Pune case | *(pause on the hit)* "In 2026, a retired engineer in Pune lost 4.4 crore rupees exactly this way." |
| 0:19–0:26 | Intro: ₹19,813 crore, 77% | "Last year, 77% of the money Indians lost to fraud went to fake investment schemes. Spam filters can't read a group chat." |
| 0:26–0:34 | Intro: SatarkAI end card | "So what if someone warned you here? This is SatarkAI." |
| 0:34–0:44 | **C1** Share | "Got a message like this? In WhatsApp, just tap Share and pick SatarkAI. It's free, and there's no login." |
| 0:44–1:04 | **C2** Result | "In seconds: high risk. It shows which stage of the scam you're in, and what they'll most likely do next, so you can stop before the next payment." |
| 1:04–1:16 | **C3** Red flags | "It highlights the exact words that are red flags. Real SEBI-registered brokers collect money only through '@valid' UPI IDs. This one isn't." |
| 1:16–1:34 | **C4** Marathi, Listen, family | "It works in ten Indian languages and reads the result aloud, for parents who find reading hard. One tap warns the whole family on WhatsApp." *(let 2 s of the Polly voice play)* |
| 1:34–1:42 | **C5** Genuine SIP | "And a genuine SIP reminder? Low risk. It doesn't cry wolf." |
| 1:42–2:08 | **C6** Already paid | "Already paid? The first hour matters most. SatarkAI tells you to call 1930 right away, and drafts your cyber-crime complaint, with the amount, transaction ID and UPI ID filled in from your screenshots." |
| 2:08–2:30 | `architecture_1080p.png` | "It's fully serverless on AWS. API Gateway and Lambda run the app. Textract reads the screenshots. Translate and Polly explain it in your language. DynamoDB keeps only anonymous counts, nothing personal. And Amazon Bedrock is built in to read the scam's stage with AI." |
| 2:30–2:45 | Intro end card (last 3 s of intro) + live URL as text | "Anyone with a phone and savings is a target. SatarkAI: check before you invest." |

That's about 330 words, comfortable for 2:45.

**If you have real test results** (for example, you checked 30 real scam messages from news or police advisories): add one line after C5: "We tested it on 30 real scam messages from news reports. It caught 28." Use only numbers you actually measured.

## Part D: Edit (CapCut or Clipchamp, both free)

1. New project, **16:9, 1080p**. Phone clips will be vertical: put them in the middle on a dark background (or use a blurred copy of the clip as the background; CapCut has "Background → Blur").
2. Drop in, in order: `1_intro_with_sound.mp4` → C1 → C2 → C3 → C4 → C5 → C6 → `architecture_1080p.png` (20 s) → last 3 s of the intro again.
3. Add your voice-over track. Line up each sentence with its clip using the table above. Trim clips to fit your voice, not the other way round.
4. **Intro audio:** lower it to about 30–40% while you speak; keep it at full volume in the silent first 3 seconds and the "Gone" hit.
5. Cut out loading waits (keep the result real; just cut the spinner).
6. Add **captions**: CapCut → Text → **Auto captions**. Many judges watch on mute. Fix any wrong words (SatarkAI, SEBI, UPI, 1930).
7. On the architecture slide, optionally add a highlight box over each service as you name it.
8. Last frame: text "SatarkAI · " + the live URL.
9. Export: 1080p, 30 fps. **Check the length is under 3:00.**

## Part E: Upload

1. Upload the MP4 to the team's Google Drive submission folder (keep the original file there, not just a link).
2. Optional: also upload to YouTube as **Unlisted** and put that link in `details.json` → `video_url`.
3. Share the Drive folder as "Anyone with the link can view", then open the link in an incognito window to confirm the video plays.
4. Rebuild the PDFs so the video link appears.
