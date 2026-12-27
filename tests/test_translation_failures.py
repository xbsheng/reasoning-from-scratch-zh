import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EN = "This paragraph about reasoning needs to be translated."
ZH = "这段关于推理的文字需要翻译。"

# The fake SDK runs the real CLI without accessing the network or a real key.
FAKE_SDK = """
import os
import time
from types import SimpleNamespace as NS
time.sleep = lambda _: None

class Unauthorized(Exception):
    status_code = 401

class OpenAI:
    def __init__(self, **kwargs):
        self.chat = NS(completions=NS(create=self.create))
        self.calls = 0

    def create(self, **kwargs):
        self.calls += 1
        mode = os.environ['TEST_MODE']
        if mode == 'invalid' or (mode == 'second_fails' and self.calls == 2):
            raise Unauthorized('private response body')
        result = '' if mode == 'empty' else '这段关于推理的文字需要翻译。'
        reason = 'length' if mode == 'truncated' else 'stop'
        return NS(choices=[NS(message=NS(content=result), finish_reason=reason)])
"""


def notebook(source, metadata=None):
    return {"cells": [{"cell_type": "markdown", "source": [source], "metadata": metadata or {}}]}


class TranslationCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.stage = self.base / "stage"
        self.stage.mkdir()
        (self.base / "openai.py").write_text(FAKE_SDK)
        self.sync = self.base / "sync.json"
        self.stats = self.base / "stats.json"
        self.marker = self.repo / ".upstream-commit"
        self.marker.write_text("old")
        self.output = self.repo / "one.ipynb"
        self.output.write_text(json.dumps(notebook("旧译文")))
        self.previous = self.output.read_bytes()
        (self.repo / "deleted.ipynb").touch()
        self.write_fixture()

    def write_fixture(self, names=("one.ipynb",)):
        for name in names:
            (self.stage / name).write_text(json.dumps(notebook(EN)))
        self.sync.write_text(json.dumps({
            "has_changes": True, "staging_dir": str(self.stage),
            "changed_files": list(names), "deleted_files": ["deleted.ipynb"],
        }))

    def run_cli(self, mode, *args):
        env = {**os.environ, "PYTHONPATH": str(self.base), "OPENAI_API_KEY": "dummy", "TEST_MODE": mode}
        return subprocess.run([sys.executable, str(ROOT / "scripts/run_translate.py"), *map(str, args)],
                              env=env, text=True, capture_output=True, timeout=10)

    def run_sync(self, mode):
        return self.run_cli(mode, self.sync, self.repo, "--incremental", "--stats-file", self.stats)

    def assert_batch_not_published(self):
        self.assertEqual(self.output.read_bytes(), self.previous)
        self.assertEqual(self.marker.read_text(), "old")
        self.assertTrue((self.repo / "deleted.ipynb").exists())
        self.assertFalse(self.stats.exists())
        self.assertEqual(list(self.repo.glob(".translation-*")), [])

    def test_401_fails_without_recording_success(self):
        result = self.run_sync("invalid")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HTTP 401", result.stderr)
        self.assertNotIn("private response body", result.stderr + result.stdout)
        self.assertNotIn("retry", result.stdout)
        self.assert_batch_not_published()

    def test_empty_and_truncated_replies_fail(self):
        for mode in ("empty", "truncated"):
            with self.subTest(mode=mode):
                result = self.run_sync(mode)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("after 3 attempts", result.stderr)
                self.assert_batch_not_published()

    def test_later_failure_does_not_replace_earlier_notebook(self):
        self.write_fixture(("one.ipynb", "two.ipynb"))
        self.assertNotEqual(self.run_sync("second_fails").returncode, 0)
        self.assertFalse((self.repo / "two.ipynb").exists())
        self.assert_batch_not_published()

    def test_success_records_real_counts_and_cache_is_reused(self):
        result = self.run_sync("success")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.stats.read_text()), {"translated": 1, "reused": 0})
        self.assertEqual(json.loads(self.output.read_text())["cells"][0]["source"], [ZH])
        self.assertFalse((self.repo / "deleted.ipynb").exists())
        result = self.run_sync("invalid")  # Must not call the API for unchanged valid cache.
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.stats.read_text()), {"translated": 0, "reused": 1})

    def test_missing_staged_notebook_fails_the_batch(self):
        self.write_fixture(("one.ipynb", "two.ipynb"))
        (self.stage / "two.ipynb").unlink()
        result = self.run_sync("success")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Notebook I/O failed for two.ipynb", result.stderr)
        self.assert_batch_not_published()

    def test_legacy_source_fallback_is_retranslated(self):
        source_hash = hashlib.sha256(EN.encode()).hexdigest()[:16]
        cached = notebook(EN, {"_translation": {"hash": source_hash, "model": "old"}})
        self.output.write_text(json.dumps(cached))
        self.previous = self.output.read_bytes()
        self.assertEqual(self.run_sync("invalid").returncode, 1)
        self.assert_batch_not_published()
        result = self.run_sync("success")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.stats.read_text()), {"translated": 1, "reused": 0})
        self.assertEqual(json.loads(self.output.read_text())["cells"][0]["source"], [ZH])


if __name__ == "__main__":
    unittest.main()
