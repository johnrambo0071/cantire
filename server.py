#!/usr/bin/env python3
from flask import Flask, Response, send_file, request
import curl_cffi.requests as cr
import os

app = Flask(__name__)

CT_BASE = "https://www.canadiantire.ca/api"
IMPERS  = "chrome120"

HDRS = {
    "Accept":                    "application/json, text/plain, */*",
    "Accept-Language":           "en-CA,en;q=0.9,fr-CA;q=0.8",
    "Accept-Encoding":           "gzip, deflate, br",
    "Referer":                   "https://www.canadiantire.ca/",
    "Origin":                    "https://www.canadiantire.ca",
    "x-web-host":                "www.canadiantire.ca",
    "baseSiteId":                "CTR",
    "bannerid":                  "CTR",
    "service-client":            "ctrweb",
    "service-version":           "ctc-dev0",
    "Ocp-Apim-Subscription-Key": "c01ef3612328420c9f5cd9277e815a0e",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/146.0.0.0 Safari/537.36"
    ),
    "x-br-ref":     "https://www.canadiantire.ca/en/promotions/clearance.html",
    "x-br-ref-url": "https://www.canadiantire.ca/en/promotions/clearance.html"
}

@app.route("/")
@app.route("/index.html")
def index():
    return send_file("index.html")

@app.route("/proxy/<path:ct_path>")
def proxy(ct_path):
    qs  = request.query_string.decode()
    url = f"{CT_BASE}/{ct_path}"
    if qs:
        url += "?" + qs

    print(f"→ {url}")
    try:
        r    = cr.get(url, headers=HDRS, impersonate=IMPERS, timeout=20)
        body = r.content
        print(f"  ← {r.status_code}  {len(body)}B")

        if body[:80].lstrip().startswith(b"<"):
            print("  ✗ Akamai HTML block")
            return Response("Blocked: Akamai returned HTML", status=503)

        ctype = r.headers.get("content-type", "application/json")
        return Response(
            body,
            status=r.status_code,
            content_type=ctype,
            headers={"Access-Control-Allow-Origin": "*"}
        )
    except Exception as e:
        print(f"  ✗ {e}")
        return Response(f"Proxy error: {e}", status=502)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port)
