#!/usr/bin/env python3
"""Sync Xiaohongshu profile and note index locally via xiaohongshu-cli (`xhs`),
and optionally rebuild the academic homepage.

Usage:
  python3 scripts/sync_xhs.py --pages 5 --build
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def find_xhs() -> str:
    for candidate in (shutil.which("xhs"), str(Path.home() / ".local/bin/xhs")):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("`xhs` executable not found. Install via `uv tool install xiaohongshu-cli`.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync Xiaohongshu notes index and rebuild homepage.")
    parser.add_argument("--pages", type=int, default=5, help="Max pages to paginate from `xhs my-notes`")
    parser.add_argument("--build", action="store_true", help="Run scripts/build.py after syncing")
    args = parser.parse_args()

    xhs_bin = find_xhs()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Profile
    prof = subprocess.run([xhs_bin, "whoami", "--json"], capture_output=True, text=True, check=True)
    (DATA_DIR / "xhs_profile.json").write_text(prof.stdout, encoding="utf-8")
    print("Updated data/xhs_profile.json")

    # 2. Paginate notes index
    all_notes = []
    seen = set()
    for page in range(args.pages):
        res = subprocess.run(
            [xhs_bin, "my-notes", "--page", str(page), "--json"],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            print(f"Stopped at page {page}: {res.stderr.strip()}")
            break
        payload = json.loads(res.stdout)
        items = payload.get("data", {}).get("notes", [])
        new_items = [x for x in items if (x.get("id") or x.get("note_id")) not in seen]
        if not new_items:
            break
        for x in new_items:
            seen.add(x.get("id") or x.get("note_id"))
            all_notes.append(x)
        time.sleep(0.6)

    (DATA_DIR / "xhs_notes_index.json").write_text(
        json.dumps(all_notes, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Indexed {len(all_notes)} notes into data/xhs_notes_index.json")

    if args.build:
        subprocess.run(["python3", str(ROOT / "scripts/build.py")], check=True)


if __name__ == "__main__":
    main()
