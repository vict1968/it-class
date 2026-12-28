import base64
import os
import urllib.request

request = urllib.request.Request("http://127.0.0.1/health")

user = os.environ.get("BASIC_AUTH_USER", "")
password = os.environ.get("BASIC_AUTH_PASSWORD", "")
if user or password:
    token = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
    request.add_header("Authorization", f"Basic {token}")

with urllib.request.urlopen(request, timeout=3) as response:
    if response.status != 200:
        raise SystemExit(1)
