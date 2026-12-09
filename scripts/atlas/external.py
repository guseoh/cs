"""Bounded public HTTP(S) link checks. Run manually or in scheduled CI, never on startup."""
import argparse
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
from pathlib import Path
from urllib.parse import parse_qsl, urljoin, urlsplit, urlunsplit

if __package__:
    from . import build, validate
else:
    import build
    import validate

TIMEOUT = 8
MAX_LINKS = 200
MAX_REDIRECTS = 3
SENSITIVE = re.compile(r"token|secret|password|passwd|credential|signature|api[-_]?key|auth|session|code|^key$|^sig$", re.I)


def target(url):
    p = urlsplit(url)
    if p.scheme not in ("https", "http") or not p.hostname or p.username or p.password:
        raise ValueError("unsupported destination")
    port = p.port or (443 if p.scheme == "https" else 80)
    if port != (443 if p.scheme == "https" else 80):
        raise ValueError("nonstandard port")
    if any(SENSITIVE.search(key) for key, _ in parse_qsl(p.query, keep_blank_values=True)):
        raise ValueError("sensitive query")
    if any(ord(c) <= 32 or ord(c) == 127 for c in url) or "\\" in url:
        raise ValueError("unsafe characters")
    host = p.hostname.encode("idna").decode("ascii")
    if host.endswith((".local", ".internal", ".localhost")) or "." not in host and ":" not in host:
        raise ValueError("nonpublic hostname")
    addresses = sorted({item[4][0] for item in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)})
    if not addresses:
        raise ValueError("no address")
    for address in addresses:
        ip = ipaddress.ip_address(address)
        ip = getattr(ip, "ipv4_mapped", None) or ip
        if not ip.is_global or ip.is_multicast:
            raise ValueError("nonpublic address")
    return p, host, port, addresses[0]


def request(url):
    p, host, port, ip = target(url)
    # Connect to the checked numeric address, not a second DNS resolution.
    conn = (http.client.HTTPSConnection(host, port, timeout=TIMEOUT, context=ssl.create_default_context())
            if p.scheme == "https" else http.client.HTTPConnection(host, port, timeout=TIMEOUT))
    conn._create_connection = lambda address, timeout, source_address=None: socket.create_connection(
        (ip, port), timeout, source_address)
    path = (p.path or "/") + ("?" + p.query if p.query else "")
    try:
        conn.request("GET", path, headers={"User-Agent": "Personal-Knowledge-Atlas/1.0", "Range": "bytes=0-1023"})
        response = conn.getresponse()
        return response.status, response.getheader("Location")
    finally:
        conn.close()


def follow(url):
    current = url
    for index in range(MAX_REDIRECTS + 1):
        status, location = request(current)
        if status not in (301, 302, 303, 307, 308):
            return status, index > 0
        if not location or index == MAX_REDIRECTS:
            return status, True
        current = urljoin(current, location)
        if urlsplit(url).scheme == "https" and urlsplit(current).scheme != "https":
            raise ValueError("HTTPS downgrade")
    raise ValueError("redirect limit")


def check(url):
    try:
        status, redirected = follow(url)
        if status in (404, 410):
            time.sleep(1)
            second, redirected_again = follow(url)
            if second in (404, 410):
                return "broken", second
            status, redirected = second, redirected_again
        if 200 <= status < 300:
            return "redirected" if redirected else "healthy", status
        if status in (401, 403):
            return "restricted", status
        if 300 <= status < 400:
            return "redirect-unresolved", status
        return "retry", status
    except ValueError:
        return "unsafe-or-unsupported", None
    except (OSError, http.client.HTTPException, UnicodeError):
        return "retry", None


def report(external):
    grouped = {}
    for url, refs in external.items():
        p = urlsplit(url)
        key = urlunsplit((p.scheme, p.netloc, p.path, p.query, ""))
        grouped.setdefault(key, set()).update(refs)
    if len(grouped) > MAX_LINKS:
        raise ValueError("link count exceeds bounded run; review scope")
    rows = []
    for url, refs in sorted(grouped.items()):
        status, code = check(url)
        # No query values or credentials in logs, artifacts or issue body.
        p = urlsplit(url)
        safe = urlunsplit((p.scheme, p.hostname or "", p.path, "", ""))
        rows.append({"url": safe, "status": status, "http": code,
                     "references": [{"path": path, "line": line} for path, line in sorted(refs)]})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        _, urls, errors, _ = validate.analyze(build.ROOT)
        if errors:
            print("Internal integrity must pass before external checks.", file=sys.stderr)
            return 1
        rows = report(urls)
        args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        counts = {status: sum(row["status"] == status for row in rows) for status in sorted({r["status"] for r in rows})}
        print(json.dumps(counts, sort_keys=True))
        return 0
    except (OSError, ValueError):
        print("External link report failed; existing sources were not modified.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
