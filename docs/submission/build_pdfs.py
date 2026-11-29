"""Build the submission PDFs from the HTML templates.

  1. Fill in docs/submission/details.json (team, URLs, real results).
  2. python docs/submission/build_pdfs.py
     -> docs/submission/SatarkAI - Idea Brief.pdf
     -> docs/submission/SatarkAI - Build Summary.pdf
Empty fields show as highlighted [fill in] boxes, so nothing is missed.
Needs: pip install playwright && playwright install chromium
"""
import asyncio
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = ('<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M32 4 8 12v18c0 15 10 26 24 30 14-4 24-15 24-30V12z" '
        'fill="#1f4c72" stroke="#39d98a" stroke-width="1.6"/><path d="M22 33l7 7 14-15" stroke="#f2a541" stroke-width="6" '
        'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
DOCS = [("idea_brief.html", "SatarkAI - Idea Brief.pdf"), ("build_summary.html", "SatarkAI - Build Summary.pdf")]


def fill(template: str, details: dict) -> str:
    def sub(m):
        key, label = m.group(1), m.group(2) or m.group(1)
        val = str(details.get(key) or "").strip()
        if not val:
            return f'<span class="fill">[{html.escape(label)}]</span>'
        if val.startswith("http"):
            return f'<a href="{html.escape(val)}">{html.escape(val.replace("https://", ""))}</a>'
        return html.escape(val)
    head = str(details.get("result_headline") or "")
    template = template.replace("{{result_headline_size}}", "19pt" if head else "11pt")
    template = template.replace("{{LOGO}}", LOGO)
    if str(details.get("bedrock_enabled", "")).strip().lower() in ("yes", "true", "1"):
        bed = ('<div class="callout green" style="margin-top:3mm"><b>Amazon Bedrock is live:</b> '
               'the deployed app uses Nova Lite for scam type, stage and next-move prediction.</div>')
    else:
        bed = ('<div class="callout" style="margin-top:3mm;font-size:9pt"><b>Amazon Bedrock:</b> the integration is built and '
               'tested against the real API definitions, but this new account\'s Bedrock access is still pending AWS\'s standard '
               'new-account verification. Until then the live app answers with the '
               'rule-based engine (every red flag, stage and the complaint draft); the AI switches on automatically, with no redeploy.</div>')
    template = template.replace("{{BEDROCK_STATUS}}", bed)
    return re.sub(r"\{\{(\w+)(?:\|([^}]*))?\}\}", sub, template)


async def main():
    from playwright.async_api import async_playwright
    details = json.load(open(os.path.join(HERE, "details.json"), encoding="utf-8"))
    async with async_playwright() as p:
        exe = os.environ.get("CHROME_PATH")
        b = await p.chromium.launch(**({"executable_path": exe} if exe else {}), args=["--no-sandbox"])
        pg = await b.new_page()
        for src, out in DOCS:
            filled = fill(open(os.path.join(HERE, src), encoding="utf-8").read(), details)
            tmp = os.path.join(HERE, "_build_" + src)
            open(tmp, "w", encoding="utf-8").write(filled)
            await pg.goto("file://" + tmp)
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(300)
            await pg.pdf(path=os.path.join(HERE, out), format="A4", print_background=True,
                         margin={"top": "0", "bottom": "0", "left": "0", "right": "0"}, prefer_css_page_size=True)
            os.remove(tmp)
            print("wrote", out)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
    sys.exit(0)
