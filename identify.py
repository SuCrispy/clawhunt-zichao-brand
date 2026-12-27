#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Print a stable fingerprint for this task package.

The fingerprint combines the semantic content (content.json), the design brief,
the four locked brand-book reference boards, the four MOSS poster assets and
their generation record. It is meant for cross-task deduplication: a different
topic, copy, palette, logo rules or reference design produces a different
fingerprint.

Usage:
    python identify.py [--json]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text_normalized(path: Path) -> str:
    """Hash a UTF-8 text file with LF normalized, so CRLF checkouts match."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", help="print only JSON")
    args = parser.parse_args()

    content = json.loads((ROOT / "input" / "content.json").read_text(encoding="utf-8"))
    semantic = {
        "task": content.get("task"),
        "event": content.get("event"),
        "brand": content.get("brand"),
        "palette": content.get("palette"),
        "pairings": content.get("pairings"),
        "type": content.get("type"),
        "logo": content.get("logo"),
        "posters": content.get("posters"),
        "applications": content.get("applications"),
        "voice": content.get("voice"),
        "footer": content.get("footer"),
        "colophon": content.get("colophon"),
        "copyNotes": content.get("copyNotes"),
    }
    semantic_hash = hashlib.sha256(
        json.dumps(semantic, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    refs = {}
    for name in ["brand-01.png", "brand-02.png", "brand-03.png", "brand-04.png"]:
        p = ROOT / "input" / "reference" / name
        refs[name] = sha256_file(p) if p.exists() else None
    refs_hash = hashlib.sha256(
        json.dumps(refs, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    posters = {}
    for name in ["poster-main.png", "poster-night.png", "poster-workshop.png", "poster-forum.png"]:
        p = ROOT / "input" / "assets" / "posters" / name
        posters[name] = sha256_file(p) if p.exists() else None
    prompts_path = ROOT / "input" / "assets" / "posters" / "prompts.json"
    posters["prompts.json"] = sha256_file(prompts_path) if prompts_path.exists() else None
    posters_hash = hashlib.sha256(
        json.dumps(posters, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    brief_hash = sha256_text_normalized(ROOT / "input" / "design-brief.md")
    fingerprint = hashlib.sha256(
        f"{semantic_hash}:{refs_hash}:{posters_hash}:{brief_hash}".encode("utf-8")
    ).hexdigest()

    out = {
        "id": "zichao-2027-brand-guidelines-replica",
        "title": content.get("task", {}).get("title"),
        "scene": content.get("task", {}).get("scene"),
        "difficulty": content.get("task", {}).get("difficulty"),
        "semantic_sha256": semantic_hash,
        "references_sha256": refs_hash,
        "posters_sha256": posters_hash,
        "design_brief_sha256": brief_hash,
        "fingerprint": fingerprint,
        "references": refs,
        "posters": posters,
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"id: {out['id']}")
        print(f"title: {out['title']}")
        print(f"scene: {out['scene']}")
        print(f"difficulty: {out['difficulty']}")
        print(f"fingerprint: {fingerprint}")
        print(f"semantic_sha256: {semantic_hash}")
        print(f"references_sha256: {refs_hash}")
        print(f"posters_sha256: {posters_hash}")
        print(f"design_brief_sha256: {brief_hash}")


if __name__ == "__main__":
    main()
