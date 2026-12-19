#!/usr/bin/env python3
"""Fast static tests for the VIRAL WORLD editorial gate."""
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate_story.py"

def run(data):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "story.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return subprocess.run([sys.executable, str(VALIDATOR), "--story", str(path)],
                              capture_output=True, text=True)

def test_placeholder_is_rejected():
    data = json.loads((ROOT / "content/episode-001/story.json").read_text(encoding="utf-8"))
    result = run(data)
    assert result.returncode != 0
    assert "VALIDATION FAILED" in result.stdout

def test_unknown_kids_status_is_rejected():
    data = json.loads((ROOT / "content/episode-001/story.json").read_text(encoding="utf-8"))
    data["made_for_kids"] = None
    result = run(data)
    assert result.returncode != 0
    assert "made_for_kids must be explicitly true or false" in result.stdout

if __name__ == "__main__":
    test_placeholder_is_rejected()
    test_unknown_kids_status_is_rejected()
    print("Editorial gate tests passed.")
