#!/usr/bin/env python3
"""
run_translate.py — Bridge script: reads sync_result.json, runs translations.

Usage:
    python run_translate.py sync_result.json repo_dir [--incremental]

This script:
  1. Reads the sync result (from sync_upstream.py)
  2. For each changed/new notebook, copies upstream version and translates
  3. In incremental mode, compares cell-by-cell and only re-translates changed cells
"""

import json
import os
import sys
import tempfile
import argparse
from pathlib import Path

# Import translation engine
sys.path.insert(0, os.path.dirname(__file__))
import translate_notebook
from translate_notebook import OpenAI, TranslationError, translate_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sync_result", help="Path to sync_result.json")
    parser.add_argument("repo_dir", nargs="?", default=".", help="Repository root directory")
    parser.add_argument("--incremental", "-i", action="store_true", help="Incremental translation")
    parser.add_argument("--model", help="Override model")
    parser.add_argument("--base-url", help="Override base URL")
    parser.add_argument("--api-key", help="Override API key")
    parser.add_argument("--stats-file", type=Path, help="Write successful cell counts as JSON")
    args = parser.parse_args()
    api_key = args.api_key or translate_notebook.API_KEY
    base_url = args.base_url or translate_notebook.BASE_URL
    if args.model:
        translate_notebook.MODEL = args.model

    def write_stats(translated=0, reused=0):
        if args.stats_file:
            args.stats_file.write_text(json.dumps({"translated": translated, "reused": reused}))

    with open(args.sync_result) as f:
        sync = json.load(f)
    if not sync.get("has_changes"):
        print("✅ No changes to translate")
        write_stats()
        return 0

    repo_dir = Path(args.repo_dir).resolve()
    staging_dir = Path(sync.get("staging_dir", repo_dir / ".upstream-staging"))
    all_files = sync.get("changed_files", []) + sync.get("new_files", [])
    deleted = sync.get("deleted_files", [])
    if all_files and not api_key:
        print("Error: OPENAI_API_KEY required", file=sys.stderr)
        return 1
    translated = reused = 0

    # Finish translating every notebook before modifying the destination tree.
    with tempfile.TemporaryDirectory(prefix=".translation-", dir=repo_dir) as temp:
        temp_dir = Path(temp)
        if all_files:
            client = OpenAI(api_key=api_key, base_url=base_url, max_retries=0, timeout=60.0)
        for filepath in all_files:
            try:
                new_count, reused_count = translate_file(
                    client, str(staging_dir / filepath), str(temp_dir / filepath),
                    incremental=args.incremental, existing_path=str(repo_dir / filepath),
                )
            except TranslationError as exc:
                print(f"✗ Translation failed for {filepath}: {exc}", file=sys.stderr)
                return 1
            except OSError as exc:
                print(f"✗ Notebook I/O failed for {filepath}: {type(exc).__name__}", file=sys.stderr)
                return 1
            translated += new_count
            reused += reused_count

        for filepath in all_files:
            destination = repo_dir / filepath
            destination.parent.mkdir(parents=True, exist_ok=True)
            staged = temp_dir / filepath
            if destination.exists():
                staged.chmod(destination.stat().st_mode & 0o777)
            staged.replace(destination)
        for filepath in deleted:
            (repo_dir / filepath).unlink(missing_ok=True)

    write_stats(translated, reused)
    print(f"✅ {len(all_files)} notebooks processed; {translated} cells translated, {reused} reused")
    return 0


if __name__ == "__main__":
    sys.exit(main())
