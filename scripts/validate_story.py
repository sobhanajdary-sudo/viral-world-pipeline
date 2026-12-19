#!/usr/bin/env python3
"""Fail-closed editorial and asset validation for VIRAL WORLD."""
import argparse
import json
import pathlib
import sys
from urllib.parse import urlparse

parser = argparse.ArgumentParser()
parser.add_argument("--story", required=True)
args = parser.parse_args()
story_path = pathlib.Path(args.story)
try:
    data = json.loads(story_path.read_text(encoding="utf-8"))
except Exception as exc:
    sys.exit(f"FAIL: cannot read story JSON: {exc}")

errors = []
required = ("id", "title", "description", "script", "facts", "media",
            "editorial_review", "made_for_kids", "language", "target_duration_seconds")
for key in required:
    if key not in data:
        errors.append(f"Missing field: {key}")

if not isinstance(data.get("made_for_kids"), bool):
    errors.append("made_for_kids must be explicitly true or false.")
if data.get("language") != "en":
    errors.append("VIRAL WORLD requires English narration and metadata.")
title = str(data.get("title", "")).strip()
if not title or len(title) > 100 or title.lower().startswith("replace with"):
    errors.append("Title must be final, non-placeholder text and at most 100 characters.")
script = str(data.get("script", "")).strip()
if len(script.split()) < 75:
    errors.append("Narration script is too short for a 45–60 second Short (minimum 75 words).")
if "replace with" in script.lower() or not script:
    errors.append("Narration script is missing or still contains placeholder text.")
duration = data.get("target_duration_seconds")
if not isinstance(duration, (int, float)) or not 45 <= duration <= 60:
    errors.append("target_duration_seconds must be between 45 and 60.")

facts = data.get("facts")
if not isinstance(facts, list) or not facts:
    errors.append("At least one sourced factual claim is required.")
else:
    for i, fact in enumerate(facts, 1):
        if not isinstance(fact, dict) or not fact.get("claim") or not fact.get("sources"):
            errors.append(f"Fact {i}: claim and source list are required.")
            continue
        for source in fact.get("sources", []):
            url = str(source.get("url", ""))
            if urlparse(url).scheme != "https" or not urlparse(url).netloc or "example.org" in url:
                errors.append(f"Fact {i}: source must use a real HTTPS URL.")
            for field in ("title", "publisher", "checked_at"):
                if not source.get(field):
                    errors.append(f"Fact {i}: source is missing {field}.")

media = data.get("media")
if not isinstance(media, list) or not media:
    errors.append("At least one documented media asset is required.")
else:
    allowed_licenses = ("public domain", "cc0", "cc by 4.0", "cc by-sa 4.0")
    for i, item in enumerate(media, 1):
        if not isinstance(item, dict):
            errors.append(f"Media {i}: invalid record.")
            continue
        for field in ("file", "source_url", "creator", "license", "license_url"):
            if not item.get(field):
                errors.append(f"Media {i}: missing {field}.")
        file_path = story_path.parent / str(item.get("file", ""))
        if not file_path.is_file():
            errors.append(f"Media {i}: file not found: {file_path}")
        if not str(item.get("source_url", "")).startswith("https://"):
            errors.append(f"Media {i}: source_url must be HTTPS.")
        if not str(item.get("license_url", "")).startswith("https://"):
            errors.append(f"Media {i}: license_url must be HTTPS.")
        license_text = str(item.get("license", "")).lower()
        if not any(license_text.startswith(x) for x in allowed_licenses):
            errors.append(f"Media {i}: license is not in the automated allow-list.")

review = data.get("editorial_review", {})
for gate in ("fact_checked", "rights_checked", "privacy_checked",
             "misleading_content_checked", "script_checked"):
    if review.get(gate) is not True:
        errors.append(f"Editorial gate not passed: {gate}")

if errors:
    print("VALIDATION FAILED")
    for error in errors:
        print("- " + error)
    sys.exit(1)
print("VALIDATION PASSED")
