"""Validate opted-in Atlas notes and generate a deterministic relationship index.

Markdown links use CommonMark tokens; Obsidian wiki links use explicit vault paths
or unique names. Evidence line numbers point to the containing Markdown block.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit, urlunsplit

from markdown_it import MarkdownIt
import yaml

if __package__:
    from . import build, blog
else:
    import build
    import blog

MD = MarkdownIt("commonmark", {"html": True})
WIKI = re.compile(r"!?\[\[([^\]\n]+)\]\]")
BLOCK = re.compile(r"(?:^|\s)\^([A-Za-z0-9-]+)\s*$")
GRAPH = "scripts/atlas/knowledge-graph.json"


def body(text):
    return re.sub(r"\A---\r?\n[\s\S]*?\r?\n---(?:\r?\n|$)", "", text, count=1)


def parsed(text):
    # Keep original line numbers after removing metadata.
    content = body(text)
    offset = text[:len(text) - len(content)].count("\n")
    return MD.parse(content), offset


def links(text):
    tokens, offset = parsed(text)
    for token in tokens:
        line = (token.map[0] if token.map else 0) + offset + 1
        if token.type == "fence" and token.info.strip() == "image-grid":
            for index, row in enumerate(token.content.splitlines(), 1):
                for match in WIKI.finditer(row):
                    yield "wiki", match[1].split("|", 1)[0], line + index
        if token.type != "inline":
            continue
        for child in token.children or []:
            if child.type in ("link_open", "image"):
                target = child.attrGet("href" if child.type == "link_open" else "src")
                if target is not None:
                    yield "markdown", target, line
            elif child.type == "text":
                for match in WIKI.finditer(child.content):
                    yield "wiki", match[1].split("|", 1)[0], line


def vault_files(root):
    files = set()
    for directory, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not (Path(directory) / d).is_symlink()
                         and d != "__pycache__")
        for name in names:
            p = Path(directory) / name
            if not name.startswith(".") and not p.is_symlink() and p.is_file():
                files.add(p.relative_to(root).as_posix())
    return files


def slug(title):
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def headings(text):
    tokens, _ = parsed(text)
    names, anchors, used = set(), set(), defaultdict(int)
    for index, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        inline = tokens[index + 1]
        title = "".join(c.content for c in inline.children or []
                        if c.type in ("text", "code_inline", "image"))
        names.add(title.casefold())
        key = slug(title)
        candidate = key
        while candidate in anchors:
            used[key] += 1
            candidate = f"{key}-{used[key]}"
        anchors.add(candidate)
    blocks = set()
    for token in tokens:
        if token.type == "inline":
            for child in token.children or []:
                if child.type == "text":
                    blocks.update(m[1] for m in BLOCK.finditer(child.content))
    return names, anchors, blocks


def normalized_path(path):
    result = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not result:
                raise ValueError("path escapes repository")
            result.pop()
        else:
            result.append(part)
    return "/".join(result)


class Resolver:
    def __init__(self, root):
        self.root = root
        self.files = vault_files(root)
        self.by_name = defaultdict(set)
        self.by_fold = defaultdict(set)
        self.cache = {}
        for path in self.files:
            name = PurePosixPath(path).name
            self.by_name[name].add(path)
            if name.endswith(".md"):
                self.by_name[name[:-3]].add(path)
            self.by_fold[path.casefold()].add(path)

    def resolve(self, source, kind, target):
        if re.search(r"[\x00-\x1f\x7f\\]", target):
            raise ValueError("unsafe path")
        raw, _, fragment = target.partition("#")
        if kind == "markdown":
            if re.search(r"%(?![0-9a-fA-F]{2})", raw + fragment):
                raise ValueError("invalid percent encoding")
            raw, fragment = unquote(raw, errors="strict"), unquote(fragment, errors="strict")
        if re.search(r"[\x00-\x1f\x7f\\]", raw + fragment):
            raise ValueError("unsafe decoded path")
        parent = PurePosixPath(source).parent.as_posix()
        if not raw:
            candidates = {source}
        else:
            if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
                raise ValueError("absolute local path")
            relative = normalized_path(parent + "/" + raw)
            options = {relative}
            if kind == "wiki":
                options.add(normalized_path(raw)) if not raw.startswith((".", "..")) else None
                if not PurePosixPath(raw).suffix:
                    options |= {p + ".md" for p in options}
                if "/" not in raw:
                    options |= self.by_name.get(raw, set())
            candidates = options & self.files
            if not candidates and any(p.casefold() in self.by_fold for p in options):
                raise ValueError("path case mismatch")
        if len(candidates) != 1:
            raise ValueError("missing target" if not candidates else "ambiguous target")
        path = next(iter(candidates))
        if len(self.by_fold[path.casefold()]) != 1:
            raise ValueError("case-colliding target")
        if fragment:
            if not path.endswith(".md"):
                # PDF page fragments etc. are not Markdown anchors.
                return path
            if path not in self.cache:
                self.cache[path] = headings((self.root / path).read_text(encoding="utf-8-sig"))
            names, anchors, blocks = self.cache[path]
            if fragment.startswith("^"):
                valid = fragment[1:] in blocks
            elif kind == "wiki":
                valid = fragment.casefold() in names
            else:
                valid = fragment in anchors
            if not valid:
                raise ValueError("missing heading or block")
        return path


def external_target(target):
    # A URI scheme (including unsupported ones) is never treated as a local path.
    return bool(re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("//"))


def external_key(target):
    p = urlsplit(target)
    if p.scheme.lower() not in ("https", "http") or not p.hostname or p.username or p.password:
        raise ValueError("unsupported external URL")
    # Only tracking parameters are removed. Fragments are retained in the graph.
    from urllib.parse import unquote_plus
    query = "&".join(item for item in p.query.split("&")
                     if not unquote_plus(item.split("=", 1)[0]).lower().startswith("utm_"))
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path, query, p.fragment))


def analyze(root):
    atlas = root / "scripts" / "atlas"
    categories, mapping = build.load_config(atlas / "config.yml")
    selected = build.notes(root, categories)
    resolver = Resolver(root)
    nodes, edges, external, errors, warnings = {}, defaultdict(set), defaultdict(set), [], []
    titles, hashes, note_ids, resource_ids = defaultdict(list), defaultdict(list), {}, {}

    def node(identifier, kind, title, href=None):
        entry = {"id": identifier, "kind": kind, "title": title}
        if href is not None:
            entry["href"] = href
        nodes[identifier] = entry

    def edge(origin, target, kind, path, line=None):
        edges[(origin, target, kind)].add((path, line or 0))

    def topic(key):
        category, sub = key
        identifier = "topic:" + category + "/" + sub
        node(identifier, "topic", categories[category]["topics"][sub])
        return identifier

    def remember_external(url, source, line=0):
        external[url].add((source, line))

    for identifier, key, title, href in selected:
        path = unquote(href)
        nid = "note:" + identifier
        note_ids[path] = nid
        node(nid, "note", title, href)
        edge(nid, topic(key), "belongs_to", path)
        titles[" ".join(title.casefold().split())].append(path)
        content = body((root / path).read_text(encoding="utf-8-sig"))
        hashes[hashlib.sha256(content.replace("\r\n", "\n").strip().encode()).hexdigest()].append(path)

    for post in blog.read_snapshot(atlas / "blog-index.json"):
        slot = mapping.get(post["category"])
        if slot is None:
            warnings.append("unmapped blog category: " + post["category"])
            continue
        url = blog.BLOG_ORIGIN + post["url"]
        nid = "blog:" + url
        node(nid, "blog", post["title"], url)
        resource_ids[url] = nid
        edge(nid, topic(tuple(slot.split("/"))), "belongs_to", "scripts/atlas/blog-index.json")
        remember_external(url, "scripts/atlas/blog-index.json")

    for key, title, url in build.curated_links(root, categories):
        nid = "resource:" + url
        node(nid, "resource", title, url)
        resource_ids[url] = nid
        source = "References/Curated/" + key[0] + ".md"
        edge(nid, topic(key), "belongs_to", source)
        remember_external(url, source)

    for source, nid in sorted(note_ids.items()):
        for kind, target, line in links((root / source).read_text(encoding="utf-8-sig")):
            try:
                if kind == "markdown" and external_target(target):
                    if target.startswith("mailto:"):
                        continue
                    url = external_key(target)
                    remember_external(url, source, line)
                    if url in resource_ids:
                        edge(nid, resource_ids[url], "references", source, line)
                else:
                    path = resolver.resolve(source, kind, target)
                    if path in note_ids and path != source:
                        edge(nid, note_ids[path], "references", source, line)
            except (ValueError, UnicodeError) as exc:
                # Avoid printing raw URLs (which can contain credentials).
                errors.append(f"{source}:{line}: {exc}")

    # A manually curated README is a separate publication surface, not a
    # graph input. Check its explicit links without generating nodes or edges.
    if build.readme_mode(root) == "manual":
        source = "README.md"
        seen_readme = set()
        for kind, target, line in links((root / source).read_text(encoding="utf-8-sig")):
            try:
                if kind == "markdown" and external_target(target):
                    if target.startswith("mailto:"):
                        continue
                    url = external_key(target)
                    remember_external(url, source, line)
                    if url in seen_readme:
                        warnings.append(f"{source}:{line}: duplicate external link")
                    seen_readme.add(url)
                else:
                    resolver.resolve(source, kind, target)
            except (ValueError, UnicodeError) as exc:
                errors.append(f"{source}:{line}: {exc}")

    for label, groups in (("duplicate title", titles), ("duplicate body", hashes)):
        for paths in groups.values():
            if len(paths) > 1:
                warnings.append(label + ": " + ", ".join(sorted(paths)))

    graph = {"schema_version": 1, "nodes": [nodes[k] for k in sorted(nodes)],
             "edges": [{"from": a, "to": b, "type": kind,
                        "evidence": [{"path": path, **({"line": line} if line else {})}
                                     for path, line in sorted(locations)]}
                       for (a, b, kind), locations in sorted(edges.items())]}
    return graph, external, sorted(set(errors)), sorted(set(warnings))


def graph_bytes(graph):
    return (json.dumps(graph, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify graph without writing")
    args = parser.parse_args()
    try:
        graph, _, errors, warnings = analyze(build.ROOT)
        for warning in warnings:
            print("Warning:", warning)
        for error in errors:
            print("Error:", error, file=sys.stderr)
        if errors:
            return 1
        output = graph_bytes(graph)
        target = build.ROOT / GRAPH
        if args.check:
            if not target.exists() or target.read_bytes() != output:
                print("Atlas graph is stale; run python scripts/atlas/validate.py.", file=sys.stderr)
                return 1
        else:
            blog.write_if_changed(target, output)
        print(f"Atlas integrity OK: {len(graph['nodes'])} nodes, {len(graph['edges'])} edges.")
        return 0
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print("Atlas integrity failed:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
