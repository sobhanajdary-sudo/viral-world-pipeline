#!/usr/bin/env python3
"""Fail-closed editorial preflight for VIRAL WORLD episode JSON files.

This checks readiness metadata only. It does not claim that source facts,
asset licences, child-audience classification, or final video quality have
been independently verified.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
REQUIRED_REVIEW = (
    "fact_checked",
    "rights_checked",
    "privacy_checked",
    "misleading_content_checked",
    "script_checked",
)


def inspect(path: Path) -> dict:
    item = {"episode": path.parent.name, "file": str(path.relative_to(ROOT)), "status": "BLOCKED", "reasons": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        item["reasons"].append(f"Invalid JSON: {exc}")
        return item

    for key in ("id", "title", "description", "script", "facts", "media_queries", "media", "editorial_review"):
        if key not in data:
            item["reasons"].append(f"Missing required field: {key}")

    script = data.get("script", "")
    words = re.findall(r"\b[\w’'-]+\b", script)
    if len(words) < 90 or len(words) > 155:
        item["reasons"].append(f"Script word count outside preflight range (90–155): {len(words)}")

    facts = data.get("facts") or []
    if not facts:
        item["reasons"].append("No sourced factual claims")
    for idx, fact in enumerate(facts, 1):
        sources = fact.get("sources") or []
        if not fact.get("claim") or not sources:
            item["reasons"].append(f"Fact {idx} has no claim or source")
        for source in sources:
            url = source.get("url", "")
            parsed = urlparse(url)
            if parsed.scheme != "https" or not parsed.netloc:
                item["reasons"].append(f"Fact {idx} has a missing or non-HTTPS source URL")

    review = data.get("editorial_review") or {}
    for key in REQUIRED_REVIEW:
        if review.get(key) is not True:
            item["reasons"].append(f"Editorial gate not approved: {key}")

    if data.get("made_for_kids") not in (True, False):
        item["reasons"].append("Made for Kids classification is unset")

    if not data.get("media"):
        item["reasons"].append("No selected media assets; asset rights cannot be verified")
    if not data.get("media_queries"):
        item["reasons"].append("No media search brief")

    if not item["reasons"]:
        item["status"] = "READY_FOR_RENDER_REVIEW"
    item["word_count"] = len(words)
    item["facts_count"] = len(facts)
    return item


def main() -> int:
    files = sorted(CONTENT.glob("*/story.json"))
    results = [inspect(path) for path in files]
    report = {
        "project": "VIRAL WORLD",
        "mode": "preflight_only_no_render_no_upload",
        "episodes_checked": len(results),
        "ready_for_render_review": sum(x["status"] == "READY_FOR_RENDER_REVIEW" for x in results),
        "blocked": sum(x["status"] == "BLOCKED" for x in results),
        "episodes": results,
    }
    out = ROOT / "preflight-report.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    # A blocked episode is a valid, explicit state—not a successful release.
    return 0


if __name__ == "__main__":
    sys.exit(main())
