#!/usr/bin/env python3
"""Validate editorial metadata and asset rights before rendering."""
import argparse, json, pathlib, sys
p=argparse.ArgumentParser(); p.add_argument("--story",required=True); a=p.parse_args()
f=pathlib.Path(a.story)
try: d=json.loads(f.read_text(encoding="utf-8"))
except Exception as e: sys.exit(f"FAIL: cannot read story JSON: {e}")
errors=[]
for k in ("id","title","description","script","facts","media","editorial_review","made_for_kids"):
    if k not in d: errors.append(f"Missing field: {k}")
if not isinstance(d.get("made_for_kids"), bool): errors.append("made_for_kids must be explicitly true or false; unknown blocks publishing.")
if not isinstance(d.get("facts"),list) or not d["facts"]: errors.append("At least one sourced factual claim is required.")
for i,x in enumerate(d.get("facts",[])):
    if not x.get("claim") or not x.get("sources"): errors.append(f"Fact {i+1}: claim and sources are required.")
    for s in x.get("sources",[]):
        if not str(s.get("url","")).startswith("https://") or "example.org" in s.get("url",""): errors.append(f"Fact {i+1}: replace placeholder/invalid source URL.")
for i,x in enumerate(d.get("media",[])):
    for k in ("file","source_url","creator","license","license_url"):
        if not x.get(k): errors.append(f"Media {i+1}: missing {k}.")
    if "example.org" in str(x.get("source_url","")) or "example.org" in str(x.get("license_url","")): errors.append(f"Media {i+1}: replace placeholder URLs.")
review=d.get("editorial_review",{})
for k in ("fact_checked","rights_checked","privacy_checked","misleading_content_checked"):
    if review.get(k) is not True: errors.append(f"Editorial gate not passed: {k}")
if errors:
    print("VALIDATION FAILED"); [print("- "+e) for e in errors]; sys.exit(1)
print("VALIDATION PASSED")
