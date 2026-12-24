"""Refresh the last valid public blog snapshot for the Atlas README."""

import argparse
import json
import re
import sys
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

BLOG_ORIGIN = "https://guseoh.github.io"
NAV_URL = BLOG_ORIGIN + "/search-index.json"
SNAPSHOT_PATH = Path(__file__).resolve().with_name("blog-index.json")
MAX_RESPONSE_BYTES = 5 * 1024 * 1024
REQUEST_TIMEOUT = 15


class RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Blog nav.json redirected")


def fetch_nav():
    request = Request(NAV_URL, headers={"Accept": "application/json"})
    with build_opener(RejectRedirects()).open(request, timeout=REQUEST_TIMEOUT) as response:
        if response.status != 200 or response.headers.get_content_type() != "application/json":
            raise ValueError("Blog nav.json did not return HTTP 200 JSON")
        raw = response.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) > MAX_RESPONSE_BYTES:
        raise ValueError("Blog nav.json exceeds the size limit")
    return raw


def text_field(value, label):
    if (
        not isinstance(value, str)
        or not value.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise ValueError(f"{label} must be a non-empty single-line string")
    return value.strip()


def blog_path(value):
    path = text_field(value, "Blog URL")
    parts = urlsplit(path)
    if (
        not path.startswith("/")
        or path.startswith("//")
        or parts.scheme
        or parts.netloc
        or "?" in path
        or "#" in path
        or re.search(r"%(?![0-9a-fA-F]{2})", path)
    ):
        raise ValueError("Blog URL must be an origin-relative path")
    segments = [unquote(part, errors="strict") for part in path.split("/")]
    if any(
        part in {".", ".."}
        or re.search(r"[/\\\x00-\x20\x7f]", part)
        for part in segments
    ) or "" in segments[1:-1]:
        raise ValueError("Blog URL contains an unsafe path segment")
    return "/".join(quote(part, safe="-._~") for part in segments)


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate field in blog JSON: {key}")
        result[key] = value
    return result


def parse_posts(raw):
    values = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_json_object)
    if not isinstance(values, list) or not values:
        raise ValueError("Blog nav.json must contain a non-empty list")

    posts = []
    seen = set()
    for index, value in enumerate(values, start=1):
        if not isinstance(value, dict):
            raise ValueError(f"Blog entry {index} must be an object")
        raw_category = text_field(value.get("category"), f"Blog entry {index} category")
        if "categoryName" in value and value.get("categoryName") is not None:
            category = raw_category
            category_name = text_field(value.get("categoryName"), f"Blog entry {index} categoryName")
        else:
            # Astro search-index.json stores display name in "category" (e.g. "Spring Security").
            category_name = raw_category
            category = re.sub(r"\s+", "-", raw_category.lower())
        raw_date = text_field(value.get("date"), f"Blog entry {index} date")
        iso_match = re.fullmatch(r"(\d{4}-\d{2}-\d{2})(?:T[0-9:.]+Z)?", raw_date)
        if not iso_match:
            raise ValueError(f"Invalid date in blog entry {index}")
        normalized_date = iso_match.group(1)
        date.fromisoformat(normalized_date)
        post = {
            "title": text_field(value.get("title"), f"Blog entry {index} title"),
            "url": blog_path(value.get("url")),
            "date": normalized_date,
            "category": category,
            "categoryName": category_name,
        }
        if post["url"] in seen:
            raise ValueError(f"Duplicate blog URL: {post['url']}")
        seen.add(post["url"])
        raw_series = value.get("series")
        if isinstance(raw_series, str) and raw_series.strip():
            post["series"] = text_field(raw_series, f"Blog entry {index} series")
        elif raw_series not in (None, ""):
            raise ValueError(f"Blog entry {index} series must be a non-empty single-line string")
        tags = value.get("tags")
        if not isinstance(tags, list):
            raise ValueError(f"Blog entry {index} tags must be a list")
        post["tags"] = [text_field(tag, f"Blog entry {index} tag") for tag in tags]
        posts.append(post)

    return sorted(posts, key=lambda post: (-date.fromisoformat(post["date"]).toordinal(), post["url"]))


def read_snapshot(path):
    return parse_posts(path.read_bytes())


def write_if_changed(path, data):
    if path.exists() and path.read_bytes() == data:
        return False

    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(data)
        if path.exists():
            temporary.chmod(path.stat().st_mode & 0o777)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return True


def refresh_snapshot(path, *, allow_removals=False):
    posts = parse_posts(fetch_nav())
    previous_urls = {post["url"] for post in read_snapshot(path)} if path.exists() else set()
    missing = previous_urls - {post["url"] for post in posts}
    if missing and not allow_removals:
        raise ValueError("Blog URLs disappeared; review the change before using --allow-removals")
    data = (json.dumps(posts, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return write_if_changed(path, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--allow-removals",
        action="store_true",
        help="accept confirmed blog URL removals for a reviewed change",
    )
    args = parser.parse_args()
    try:
        changed = refresh_snapshot(SNAPSHOT_PATH, allow_removals=args.allow_removals)
    except (OSError, ValueError) as error:
        print(f"Atlas blog snapshot was kept: {error}", file=sys.stderr)
        return 1
    print("Updated blog snapshot." if changed else "Blog snapshot is current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
