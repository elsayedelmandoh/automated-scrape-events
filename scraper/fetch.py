"""One HTTP fetch, with the headers a browser sends.

No JavaScript is executed here: whatever is in the HTML is what the scraper sees,
which is the point of the site report.
"""
import gzip
import time
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9",
}


def fetch(url, timeout=30):
    """Return (status, final_url, body_text, elapsed_seconds, error)."""
    started = time.time()
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
            return r.status, r.geturl(), raw.decode("utf-8", "replace"), time.time() - started, ""
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", "replace")
        except Exception:
            pass
        return e.code, url, body, time.time() - started, f"HTTP {e.code} {e.reason}"
    except Exception as e:  # timeouts, DNS, TLS
        return 0, url, "", time.time() - started, f"{type(e).__name__}: {e}"
