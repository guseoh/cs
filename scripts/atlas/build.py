"""Generate the README knowledge index from local sources."""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, unquote_plus, urlsplit, urlunsplit

import yaml

if __package__:
    from .blog import BLOG_ORIGIN, read_snapshot, text_field, write_if_changed
else:
    from blog import BLOG_ORIGIN, read_snapshot, text_field, write_if_changed

ROOT = Path(__file__).resolve().parents[2]
NOTE_DIRECTORIES = ("Study", "Book", "Project", "Research")
START = "<!-- ATLAS:START -->"
END = "<!-- ATLAS:END -->"
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
NOTE_ID = re.compile(r"KN-(?!0000)[0-9]{4}")
CURATED_LINK = re.compile(r"- \[([^\]]+)\]\(([^()\s<>]+)\) — (.+)")


class UniqueYamlLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep=deep)
        if len(mapping) != len(node.value):
            raise ValueError("Duplicate YAML mapping key")
        return mapping


def yaml_mapping(source, name):
    data = yaml.load(source, Loader=UniqueYamlLoader)
    if not isinstance(data, dict):
        raise ValueError(f"{name}: expected a YAML mapping")
    return data


def load_config(path):
    config = yaml_mapping(path.read_text(encoding="utf-8"), path)
    categories = config.get("categories")
    if not isinstance(categories, dict) or not categories:
        raise ValueError("Atlas config must contain categories")
    for category, entry in categories.items():
        if not isinstance(category, str) or not SLUG.fullmatch(category):
            raise ValueError(f"Invalid category ID: {category}")
        if not isinstance(entry, dict):
            raise ValueError(f"{category}: expected a category mapping")
        text_field(entry.get("title"), f"{category} title")
        topics = entry.get("topics")
        if not isinstance(topics, dict) or not topics:
            raise ValueError(f"{category}: expected topics")
        for topic, label in topics.items():
            if not isinstance(topic, str) or not SLUG.fullmatch(topic):
                raise ValueError(f"Invalid topic ID: {topic}")
            text_field(label, f"{category}/{topic} title")
    mapping = config.get("blog_categories")
    if not isinstance(mapping, dict):
        raise ValueError("Atlas config must contain blog_categories")
    for category, key in mapping.items():
        text_field(category, "Blog category")
        if not isinstance(key, str) or key.count("/") != 1:
            raise ValueError(f"Invalid blog mapping: {category}")
        check_topic(categories, *key.split("/"), source=f"blog category {category}")
    return categories, mapping


def check_topic(categories, category, topic, *, source):
    if (
        not isinstance(category, str)
        or not isinstance(topic, str)
        or category not in categories
        or topic not in categories[category]["topics"]
    ):
        raise ValueError(f"{source}: unknown topic {category}/{topic}")
    return category, topic


def note_metadata(path):
    with path.open(encoding="utf-8-sig") as stream:
        if stream.readline().rstrip("\r\n") != "---":
            return {}
        header = []
        for line in stream:
            if line.rstrip("\r\n") == "---":
                break
            header.append(line)
        else:
            if any(line.startswith(("atlas_id:", "atlas_include:")) for line in header):
                raise ValueError(f"{path}: unclosed Atlas frontmatter")
            return {}
    if not any(line.startswith(("atlas_id:", "atlas_include:")) for line in header):
        return {}
    return yaml_mapping("".join(header), path)


def notes(root, categories):
    ids = {}
    selected = []
    for directory in NOTE_DIRECTORIES:
        for path in sorted((root / directory).rglob("*.md")):
            if path.is_symlink() or not path.is_file():
                continue
            meta = note_metadata(path)
            if not meta:
                continue
            relative = path.relative_to(root).as_posix()
            identifier = meta.get("atlas_id")
            if "atlas_id" in meta:
                if not isinstance(identifier, str) or not NOTE_ID.fullmatch(identifier):
                    raise ValueError(f"{relative}: invalid atlas_id")
                if identifier in ids:
                    raise ValueError(f"Duplicate atlas_id {identifier}: {ids[identifier]} and {relative}")
                ids[identifier] = relative
            include = meta.get("atlas_include", False)
            if type(include) is not bool:
                raise ValueError(f"{relative}: atlas_include must be a YAML boolean")
            if not include:
                continue
            if identifier is None:
                raise ValueError(f"{relative}: atlas_id is required when atlas_include is true")
            key = check_topic(categories, meta.get("atlas_category"), meta.get("atlas_topic"), source=relative)
            title = text_field(meta.get("title"), f"{relative} title")
            selected.append((identifier, key, title, quote(relative, safe="/-._~")))
    return sorted(selected)


def curated_url(raw):
    if re.search(r"[\s\\<>]", raw):
        raise ValueError("Curated URL contains unsupported characters")
    url = urlsplit(raw)
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError("Curated URL must be HTTPS without credentials")
    query = "&".join(
        item for item in url.query.split("&")
        if not unquote_plus(item.split("=", 1)[0]).lower().startswith("utm_")
    )
    return urlunsplit((url.scheme, url.netloc.lower(), url.path, query, url.fragment))


def curated_links(root, categories):
    for path in sorted((root / "References" / "Curated").glob("*.md")):
        if path.is_symlink():
            raise ValueError(f"{path.name}: Curated index must be a regular file")
        category = path.stem
        if category not in categories:
            raise ValueError(f"{path.name}: unknown Curated category")
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            source = f"{path.name}:{number}"
            if number == 1:
                if not line.startswith("# "):
                    raise ValueError(f"{source}: expected a category heading")
                key = None
            elif line.startswith("## "):
                key = check_topic(categories, category, line[3:], source=source)
            elif line.strip():
                link = CURATED_LINK.fullmatch(line)
                if not key or not link:
                    raise ValueError(f"{source}: expected a topic heading or a link with a reason")
                yield key, text_field(link[1], source), curated_url(link[2])


def link_line(title, href):
    escaped = re.sub(r"([\\\[\]_*~<>])", r"\\\1", title)
    return f"- [{escaped}]({href})"


def render_index(root):
    atlas = root / "scripts" / "atlas"
    categories, mapping = load_config(atlas / "config.yml")
    groups = defaultdict(list)
    seen = set()

    def add(key, title, href):
        if href in seen:
            raise ValueError(f"Duplicate README link: {href}")
        seen.add(href)
        groups[key].append(link_line(title, href))

    for _, key, title, href in notes(root, categories):
        add(key, title, href)

    unmapped = set()
    for post in read_snapshot(atlas / "blog-index.json"):
        slot = mapping.get(post["category"])
        if slot is None:
            unmapped.add(post["category"])
            continue
        add(tuple(slot.split("/")), post["title"] + " (블로그)", BLOG_ORIGIN + post["url"])

    for key, title, href in curated_links(root, categories):
        add(key, title, href)

    lines = []
    for category, entry in categories.items():
        populated = [topic for topic in entry["topics"] if (category, topic) in groups]
        if not populated:
            continue
        lines.extend(("", f"### {entry['title']}"))
        for topic in populated:
            lines.extend(("", f"#### {entry['topics'][topic]}", "", *groups[(category, topic)]))
    if unmapped:
        print(f"Atlas skipped unmapped blog categories: {', '.join(sorted(unmapped))}", file=sys.stderr)
    return lines


def readme_mode(root):
    path = root / "scripts" / "atlas" / "config.yml"
    config = yaml_mapping(path.read_text(encoding="utf-8"), path)
    mode = config.get("readme_mode", "generated")
    if mode not in ("manual", "generated"):
        raise ValueError("readme_mode must be manual or generated")
    return mode


def generated_readme(root):
    original = (root / "README.md").read_bytes()
    source = original.decode("utf-8")
    if readme_mode(root) == "manual":
        if START in source or END in source:
            raise ValueError("Manual README must not contain Atlas markers")
        # Keep source and duplicate validation even without publishing its index.
        render_index(root)
        return original
    if source.count(START) != 1 or source.count(END) != 1:
        raise ValueError("README must contain exactly one Atlas marker pair")
    start = re.search(r"(?m)^" + re.escape(START) + r"(\r?\n)", source)
    end = re.search(r"(?m)^" + re.escape(END) + r"(?:\r?\n|\Z)", source)
    if not start or not end or start.end() > end.start():
        raise ValueError("README Atlas markers must be standalone lines in start/end order")
    newline = start[1]
    section = "".join(line + newline for line in render_index(root))
    if section:
        section += newline
    return (source[:start.end()] + section + source[end.start():]).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if README differs without writing")
    args = parser.parse_args()
    readme = ROOT / "README.md"
    try:
        output = generated_readme(ROOT)
        if args.check:
            if output != readme.read_bytes():
                print("Atlas README is stale; run python scripts/atlas/build.py.", file=sys.stderr)
                return 1
            print("Atlas README is current.")
        else:
            changed = write_if_changed(readme, output)
            print("Updated Atlas README." if changed else "Atlas README is current.")
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"Atlas README was kept: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
