"""Regression tests for the revision-bound read-only index."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from scripts.export_daily_tech_index import index_lines
from scripts.test_daily_tech import ARTICLE

BASE = """filters:
  and:
    - file.inFolder("References/Tech Articles/Articles")
views:
  - name: 최근 수집
  - name: 날짜별
    groupBy:
      property: note.collected
  - name: 월별
    groupBy:
      property: formula.month
  - name: 태그별
    groupBy:
      property: note.topic
  - name: 읽기 대기
  - name: 학습 완료
  - name: 전체 자료
"""


class IndexTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "References/Tech Articles/Articles/2026"
        self.folder.mkdir(parents=True)
        (self.folder.parent.parent / "기술 자료.base").write_text(BASE, encoding="utf-8")
        self.note = self.folder / "2026-11-05-example.md"
        self.note.write_text(ARTICLE, encoding="utf-8")
        (self.root / "scripts").mkdir()
        (self.root / "scripts/validate_daily_tech.py").write_text("# fixture\n", encoding="utf-8")
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True,
                              capture_output=True, text=True, encoding="utf-8").stdout.strip()

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")

    def test_index_matches_committed_tree_and_canonical_url(self):
        meta, chunk, end = [json.loads(line.split(" ", 1)[1]) for line in index_lines(self.root)]
        self.assertEqual(self.git("rev-parse", "HEAD"), meta["head"])
        self.assertEqual(self.git("rev-parse", "HEAD:References/Tech Articles/Articles"), meta["archive_tree"])
        self.assertEqual(self.git("rev-parse", "HEAD:scripts/validate_daily_tech.py"), meta["validator_blob"])
        self.assertEqual(1, meta["count"])
        self.assertEqual(1, meta["chunks"])
        self.assertEqual({"i": 0, "urls": ["https://example.org/article"]}, chunk)
        self.assertEqual({"head": meta["head"], "count": 1}, end)
        self.assertEqual("", self.git("status", "--porcelain"))

    def test_reject_dirty_and_untracked_articles(self):
        original = self.note.read_text(encoding="utf-8")
        self.note.write_text(original + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "dirty"):
            index_lines(self.root)
        self.note.write_text(original, encoding="utf-8")
        (self.folder / "2026-11-05-new.md").write_text(original, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "dirty"):
            index_lines(self.root)

    def test_reject_committed_duplicate(self):
        (self.folder / "2026-11-05-duplicate.md").write_text(ARTICLE, encoding="utf-8")
        self.commit()
        with self.assertRaisesRegex(ValueError, "duplicate canonical URL"):
            index_lines(self.root)

    def test_unrelated_commit_preserves_archive_identity(self):
        first = json.loads(index_lines(self.root)[0].split(" ", 1)[1])
        (self.root / "unrelated.txt").write_text("hello", encoding="utf-8")
        self.commit()
        second = json.loads(index_lines(self.root)[0].split(" ", 1)[1])
        self.assertNotEqual(first["head"], second["head"])
        self.assertEqual(first["archive_tree"], second["archive_tree"])
        self.assertEqual(first["validator_blob"], second["validator_blob"])


if __name__ == "__main__":
    unittest.main()
