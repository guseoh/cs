#!/usr/bin/env python3
"""Read-only, revision-bound URL index for a successful Daily Tech CI checkout."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

try:
    from scripts.validate_daily_tech import ARTICLES, ROOT, canonical_url, split_note, validate_archive
except ModuleNotFoundError:
    from validate_daily_tech import ARTICLES, ROOT, canonical_url, split_note, validate_archive

VALIDATOR = "scripts/validate_daily_tech.py"
CHUNK_SIZE = 20


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True,
        encoding="utf-8", check=True,
    ).stdout


def index_lines(root: Path = ROOT) -> list[str]:
    if git(root, "status", "--porcelain", "--untracked-files=all", "--", str(ARTICLES), VALIDATOR).strip():
        raise ValueError("archive or validator checkout is dirty")
    head = git(root, "rev-parse", "HEAD").strip()
    archive_tree = git(root, "rev-parse", f"{head}:{ARTICLES.as_posix()}").strip()
    validator_blob = git(root, "rev-parse", f"{head}:{VALIDATOR}").strip()
    tracked = set(git(root, "ls-tree", "-r", "--name-only", "-z", head, "--", ARTICLES.as_posix()).split("\0"))
    tracked.discard("")
    notes = sorted((root / ARTICLES).rglob("*.md"))
    if {p.relative_to(root).as_posix() for p in notes} != {p for p in tracked if p.endswith(".md")}:
        raise ValueError("article checkout differs from the committed tree")
    errors = validate_archive(root)
    if errors:
        raise ValueError("\n".join(errors))
    urls = sorted(canonical_url(split_note(p.read_text(encoding="utf-8"))[0]["url"]) for p in notes)
    if len(urls) != len(set(urls)):
        raise ValueError("duplicate canonical URL")
    if git(root, "rev-parse", "HEAD").strip() != head:
        raise ValueError("HEAD changed during index creation")
    chunks = [urls[i:i + CHUNK_SIZE] for i in range(0, len(urls), CHUNK_SIZE)]
    encode = lambda value: json.dumps(value, ensure_ascii=True, separators=(",", ":"))
    meta = {"schema": 1, "head": head, "archive_tree": archive_tree,
            "validator_blob": validator_blob, "count": len(urls), "chunks": len(chunks)}
    return ["DAILY_TECH_INDEX_META " + encode(meta),
            *("DAILY_TECH_INDEX_CHUNK " + encode({"i": i, "urls": chunk})
              for i, chunk in enumerate(chunks)),
            "DAILY_TECH_INDEX_END " + encode({"head": head, "count": len(urls)})]


def main() -> int:
    try:
        for line in index_lines():
            print(line)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print("ERROR:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
