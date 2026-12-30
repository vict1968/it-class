import base64
import os
import ssl
import sys
import urllib.error
import urllib.request

SSL_SITE_ENABLED = "/etc/apache2/sites-enabled/it-class-ssl.conf"


def main() -> int:
    use_https = os.path.exists(SSL_SITE_ENABLED)
    url = "https://127.0.0.1/health" if use_https else "http://127.0.0.1/health"
    request = urllib.request.Request(url)

    user = os.environ.get("BASIC_AUTH_USER", "")
    password = os.environ.get("BASIC_AUTH_PASSWORD", "")
    if user or password:
        token = base64.b64encode(f"{user}:{password}".encode()).decode("ascii")
        request.add_header("Authorization", f"Basic {token}")

    kwargs = {"timeout": 3}
    if use_https:
        kwargs["context"] = ssl._create_unverified_context()

    try:
        with urllib.request.urlopen(request, **kwargs) as response:
            if response.status != 200:
                print(f"healthcheck failed: HTTP {response.status}", file=sys.stderr)
                return 1
    except urllib.error.HTTPError as exc:
        print(f"healthcheck failed: HTTP {exc.code}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, OSError) as exc:
        print(f"healthcheck failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
