"""AWS Lambda entry point (API Gateway HTTP API, payload v2)."""
from __future__ import annotations

import base64
import json
import mimetypes
import os
import traceback

import analyzer
import aws

MAX_BODY = 5_500_000  # Lambda sync payload limit is 6 MB

# The website files. deploy.sh copies frontend/ into src/web/ before deploying, so the
# same Lambda can serve the site when CloudFront isn't available (new, unverified accounts).
_HERE = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = next((d for d in (os.path.join(_HERE, "web"), os.path.join(_HERE, "..", "..", "frontend"))
                if os.path.isdir(d)), None)
TYPES = {".webmanifest": "application/manifest+json", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".html": "text/html; charset=utf-8", ".png": "image/png",
         ".svg": "image/svg+xml", ".json": "application/json"}


def _static(path: str):
    """Serve a file from WEB_DIR. Paths are resolved and must stay inside WEB_DIR."""
    if WEB_DIR is None:
        return {"statusCode": 404, "headers": {"Content-Type": "text/plain"}, "body": "Not found"}
    rel = path.lstrip("/") or "index.html"
    root = os.path.realpath(WEB_DIR)
    full = os.path.realpath(os.path.join(root, rel))
    if not full.startswith(root + os.sep) or not os.path.isfile(full):
        # unknown page: serve the app shell (single-page app), never files outside WEB_DIR
        full = os.path.join(root, "index.html")
    ext = os.path.splitext(full)[1].lower()
    ctype = TYPES.get(ext) or mimetypes.guess_type(full)[0] or "application/octet-stream"
    with open(full, "rb") as fh:
        data = fh.read()
    text = ctype.startswith("text/") or "json" in ctype or "javascript" in ctype or "svg" in ctype
    cache = "no-cache" if ext in (".html", ".js", ".webmanifest") else "public, max-age=86400"
    headers = {"Content-Type": ctype, "Cache-Control": cache, "X-Content-Type-Options": "nosniff"}
    if text:
        return {"statusCode": 200, "headers": headers, "body": data.decode("utf-8")}
    return {"statusCode": 200, "headers": headers, "body": base64.b64encode(data).decode(), "isBase64Encoded": True}


def _resp(status: int, body: dict):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "content-type",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
            "Cache-Control": "no-store",
        },
        "body": json.dumps(body, ensure_ascii=False),
    }


def handler(event, context=None):
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    path = event.get("rawPath", "/")
    if not path.startswith("/api"):
        if method in ("GET", "HEAD"):
            return _static(path)
        if path == "/share" and method == "POST":
            # share target before the service worker is installed: just open the app
            return {"statusCode": 303, "headers": {"Location": "/"}, "body": ""}
        return _resp(404, {"error": "Not found"})
    path = path[4:] or "/"
    if method == "OPTIONS":
        return _resp(204, {})

    try:
        raw = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode("utf-8")
        if len(raw) > MAX_BODY:
            return _resp(413, {"error": "Screenshots are too large. Please send up to 3 smaller images."})
        body = json.loads(raw) if method == "POST" else {}

        if path == "/health":
            return _resp(200, {"ok": True, "model": aws.MODEL_ID, "mock": aws.MOCK})
        if path == "/analyze" and method == "POST":
            if not (body.get("text") or body.get("images")):
                return _resp(400, {"error": "Paste a message or add a screenshot."})
            try:
                return _resp(200, analyzer.analyze(body))
            except analyzer.UnreadableInput as e:
                return _resp(422, {"error": str(e)})
        if path == "/speak" and method == "POST":
            try:
                audio = aws.speak(body.get("text", ""), body.get("lang", "en"))
            except ValueError as e:
                return _resp(400, {"error": str(e)})
            return _resp(200, {"audio": audio, "format": "mp3"})
        if path == "/trends":
            return _resp(200, analyzer.trends())
        return _resp(404, {"error": "Not found"})
    except json.JSONDecodeError:
        return _resp(400, {"error": "Bad request"})
    except Exception:
        traceback.print_exc()  # goes to CloudWatch Logs
        return _resp(500, {"error": "Something went wrong. Please try again."})
