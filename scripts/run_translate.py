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
from translate_notebook import (
    OpenAI, API_KEY, BASE_URL, MODEL,
    TranslationError, translate_file, translate_text,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sync_result", nargs="?", help="Path to sync_result.json")
    parser.add_argument("repo_dir", nargs="?", default=".", help="Repository root directory")
    parser.add_argument("--incremental", "-i", action="store_true", help="Incremental translation")
    parser.add_argument("--model", help="Override model")
    parser.add_argument("--base-url", help="Override base URL")
    parser.add_argument("--api-key", help="Override API key")
    parser.add_argument("--stats-file", type=Path, help="Write successful cell counts as JSON")
    parser.add_argument("--check-api", action="store_true", help="Translate one fixed sample without writing files")
    args = parser.parse_args()
    if not args.check_api and not args.sync_result:
        parser.error("sync_result is required unless --check-api is used")

    global API_KEY, BASE_URL, MODEL
    if args.api_key:
        API_KEY = args.api_key
    if args.base_url:
        BASE_URL = args.base_url
    if args.model:
        MODEL = args.model

    if not API_KEY:
        print("Error: OPENAI_API_KEY required", file=sys.stderr)
        sys.exit(1)

    def write_stats(translated=0, reused=0):
        if args.stats_file:
            args.stats_file.write_text(json.dumps({"translated": translated, "reused": reused}))

    if args.check_api:
        client = OpenAI(api_key=API_KEY, base_url=BASE_URL, max_retries=0, timeout=30.0)
        try:
            translate_text(client, "The model learns to solve a simple reasoning problem.")
        except TranslationError as exc:
            print(f"✗ API check failed: {exc}", file=sys.stderr)
            return 1
        print("✅ API returned a complete, non-empty response to the test translation")
        return 0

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
    translated = reused = 0

    # An unsuccessful batch leaves all previous notebooks and deletions untouched.
    with tempfile.TemporaryDirectory(prefix=".translation-", dir=repo_dir) as temp:
        temp_dir = Path(temp)
        if all_files:
            client = OpenAI(api_key=API_KEY, base_url=BASE_URL, max_retries=0, timeout=60.0)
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
            (temp_dir / filepath).replace(destination)
        for filepath in deleted:
            (repo_dir / filepath).unlink(missing_ok=True)

    write_stats(translated, reused)
    print(f"✅ {len(all_files)} notebooks processed; {translated} cells translated, {reused} reused")
    return 0


if __name__ == "__main__":
    sys.exit(main())
