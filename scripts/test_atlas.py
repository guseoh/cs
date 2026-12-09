import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

from scripts.atlas import blog, build


def post(url="/blog/example/", **overrides):
    return {
        "title": "Blog example",
        "url": url,
        "date": "2026-08-20",
        "category": "db",
        "categoryName": "DB",
        "tags": [],
        **overrides,
    }


def feed(*posts):
    return json.dumps(posts).encode("utf-8")


class BlogSnapshotTest(unittest.TestCase):
    def test_same_entries_in_different_order_keep_snapshot_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "blog-index.json"
            a, b = post("/a/"), post("/b/", date="2026-08-21")
            with patch.object(blog, "fetch_nav", side_effect=(feed(a, b), feed(b, a))):
                self.assertTrue(blog.refresh_snapshot(target))
                original = target.read_bytes()
                self.assertFalse(blog.refresh_snapshot(target))
            self.assertEqual(original, target.read_bytes())
            self.assertEqual([item["url"] for item in blog.read_snapshot(target)], ["/b/", "/a/"])

    def test_failure_empty_invalid_or_removed_url_does_not_replace_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "blog-index.json"
            original = feed(post(), post("/blog/keep/"))
            target.write_bytes(original)
            invalid = (OSError("offline"), b"[]", b"<html>", feed(post(tags=None)), feed(post()))
            for response in invalid:
                with self.subTest(response=response):
                    kwargs = {"side_effect": response} if isinstance(response, Exception) else {"return_value": response}
                    with patch.object(blog, "fetch_nav", **kwargs), self.assertRaises((OSError, ValueError)):
                        blog.refresh_snapshot(target)
                    self.assertEqual(target.read_bytes(), original)
            with patch.object(blog, "fetch_nav", return_value=feed(post())):
                self.assertTrue(blog.refresh_snapshot(target, allow_removals=True))
            self.assertEqual([item["url"] for item in blog.read_snapshot(target)], ["/blog/example/"])

    def test_rejects_unsafe_and_duplicate_blog_routes(self):
        for route in ("//example.com/post", "/a/%2e%2e/b", "/%2Fother", "/a?b", "/a#where"):
            with self.subTest(route=route), self.assertRaises(ValueError):
                blog.parse_posts(feed(post(route)))
        with self.assertRaisesRegex(ValueError, "Duplicate blog URL"):
            blog.parse_posts(feed(post("/%61/"), post("/a/")))

    def test_fetch_rejects_oversize_and_wrong_media_type(self):
        response = Mock(status=200)
        response.headers.get_content_type.return_value = "application/json"
        opener = MagicMock()
        opener.open.return_value.__enter__.return_value = response
        response.read.return_value = b"x" * (blog.MAX_RESPONSE_BYTES + 1)
        with patch.object(blog, "build_opener", return_value=opener), self.assertRaisesRegex(ValueError, "size limit"):
            blog.fetch_nav()
        response.headers.get_content_type.return_value = "text/html"
        with patch.object(blog, "build_opener", return_value=opener), self.assertRaisesRegex(ValueError, "HTTP 200 JSON"):
            blog.fetch_nav()
        with self.assertRaisesRegex(ValueError, "redirected"):
            blog.RejectRedirects().redirect_request(None, None, 302, None, {}, "https://example.net/")


class ReadmeBuildTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.readme = self.root / "README.md"
        self.original_readme = (
            "운영 안내\r\n\r\n<!-- ATLAS:START -->\r\nold\r\n<!-- ATLAS:END -->\r\n\r\n운영 문서\r\n"
        ).encode("utf-8")
        self.readme.write_bytes(self.original_readme)
        self.write(
            "scripts/atlas/config.yml",
            "categories:\n  database:\n    title: 데이터베이스\n    topics:\n"
            "      schema: 스키마\n      empty: 빈 항목\nblog_categories:\n  db: database/schema\n",
        )
        self.write("scripts/atlas/blog-index.json", feed(post()).decode())
        self.write(
            "References/Curated/database.md",
            "# 데이터베이스\n\n## schema\n\n- [Guide](https://example.org/guide?view=full&utm_source=test#intro) — 이유.\n",
        )
        self.note("Study/가 + 나.md", "KN-0001", "클래스 [예시]")

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text.encode("utf-8"))

    def note(self, path, identifier, title, include="true"):
        self.write(
            path,
            f"---\natlas_id: {identifier}\natlas_include: {include}\n"
            f"atlas_category: database\natlas_topic: schema\ntitle: '{title}'\n---\n\n원본 본문\n",
        )

    def test_preserves_readme_outside_markers_and_is_idempotent(self):
        self.note("Study/hidden.md", "KN-0010", "Opt-out", include="false")
        self.note("Wiki/excluded.md", "KN-0020", "Excluded")
        self.note("References/Tech Articles/excluded.md", "KN-0030", "Excluded")
        generated = build.generated_readme(self.root)
        self.assertTrue(generated.startswith("운영 안내\r\n\r\n<!-- ATLAS:START -->\r\n".encode()))
        self.assertTrue(generated.endswith("<!-- ATLAS:END -->\r\n\r\n운영 문서\r\n".encode()))
        rendered = generated.decode()
        self.assertIn(r"[클래스 \[예시\]](Study/%EA%B0%80%20%2B%20%EB%82%98.md)", rendered)
        self.assertIn("https://example.org/guide?view=full#intro", rendered)
        self.assertLess(rendered.index("Study/"), rendered.index(blog.BLOG_ORIGIN))
        self.assertLess(rendered.index(blog.BLOG_ORIGIN), rendered.index("https://example.org"))
        for omitted in ("Opt-out", "Excluded", "빈 항목", "utm_source"):
            self.assertNotIn(omitted, rendered)
        self.assertTrue(build.write_if_changed(self.readme, generated))
        self.assertEqual(generated, build.generated_readme(self.root))
        self.assertFalse(build.write_if_changed(self.readme, generated))

    def test_rejects_duplicate_ids_and_canonical_links(self):
        self.note("Study/duplicate.md", "KN-0001", "Duplicate")
        with self.assertRaisesRegex(ValueError, "Duplicate atlas_id"):
            build.generated_readme(self.root)
        (self.root / "Study" / "duplicate.md").unlink()
        self.write(
            "References/Curated/database.md",
            "# Database\n## schema\n- [A](https://example.org/guide?utm_source=a) — reason\n"
            "- [B](https://example.org/guide) — reason\n",
        )
        with self.assertRaisesRegex(ValueError, "Duplicate README link"):
            build.generated_readme(self.root)
        self.assertEqual(self.readme.read_bytes(), self.original_readme)

    def test_invalid_markers_and_note_metadata_fail_without_writing(self):
        for markers in ("<!-- ATLAS:END -->\n<!-- ATLAS:START -->\n", "missing\n",
                        "<!-- ATLAS:START -->\n<!-- ATLAS:START -->\n<!-- ATLAS:END -->\n"):
            with self.subTest(markers=markers):
                self.readme.write_bytes(markers.encode())
                with self.assertRaisesRegex(ValueError, "marker"):
                    build.generated_readme(self.root)
                self.assertEqual(self.readme.read_bytes(), markers.encode())
        self.readme.write_bytes(self.original_readme)
        self.note("Study/invalid.md", "KN-0010", "Invalid", include='"true"')
        with self.assertRaisesRegex(ValueError, "YAML boolean"):
            build.generated_readme(self.root)
        self.assertEqual(self.readme.read_bytes(), self.original_readme)

    def test_unmapped_blog_category_is_reported(self):
        self.write("scripts/atlas/blog-index.json", feed(post(category="new-category")).decode())
        with patch("sys.stderr") as stderr:
            result = build.generated_readme(self.root).decode()
        self.assertNotIn("Blog example", result)
        self.assertIn("new-category", "".join(str(c) for c in stderr.write.call_args_list))


if __name__ == "__main__":
    unittest.main()
