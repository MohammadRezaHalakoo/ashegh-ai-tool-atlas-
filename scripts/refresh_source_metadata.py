"""Refresh public GitHub metadata only. No code execution, no private registry access."""
import argparse
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/public_examples.json"
DEST = ROOT / "data/source_metadata.json"
API = "https://api.github.com/repos/"
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "ashegh-ai-tool-atlas-public-metadata"}
if os.environ.get("GITHUB_TOKEN"):
    HEADERS["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]

def snapshot(repo_id):
    slug = repo_id.removeprefix("github:")
    req = urllib.request.Request(API + slug, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as response:
        d = json.load(response)
    return {
        "id": repo_id,
        "canonical_url": d.get("html_url"),
        "stars": d.get("stargazers_count"),
        "forks": d.get("forks_count"),
        "archived": d.get("archived"),
        "last_push": d.get("pushed_at"),
        "license_spdx": (d.get("license") or {}).get("spdx_id") or "UNKNOWN",
        "license_note": "GitHub-reported SPDX metadata only; not a legal review",
        "source": API + slug,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "review_status": "METADATA_ONLY_NOT_AUDITED",
    }

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--missing-only", action="store_true", help="Refresh only IDs without a stored observation")
    parser.add_argument("--max-requests", type=int, default=80, help="Hard cap for missing-only runs (1–80)")
    args = parser.parse_args(argv)
    if not 1 <= args.max_requests <= 80:
        parser.error("--max-requests must be between 1 and 80")
    catalog = json.loads(SOURCE.read_text(encoding="utf-8"))
    existing = {}
    if DEST.exists():
        existing = {x["id"]: x for x in json.loads(DEST.read_text(encoding="utf-8")).get("items", [])}
    errors = []
    ids = list(dict.fromkeys(item["id"] for item in catalog["items"]))
    missing = [key for key in ids if key not in existing]
    selected = missing[:args.max_requests] if args.missing_only else ids
    print("Metadata request plan:", len(selected), "of", len(ids), "catalogue IDs;", len(missing), "missing before refresh")
    for key in selected:
        try:
            existing[key] = snapshot(key)
            print("Updated", key)
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
            errors.append(key + ": " + str(exc))
            print("Unavailable", key, exc)
        time.sleep(0.2)
    if not existing:
        raise SystemExit("No verified source metadata available; refusing empty output")
    output = {"schema_version": "1.0", "source": "GitHub REST public repository metadata", "items": [existing[k] for k in sorted(existing)]}
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if errors:
        print("Partial metadata refresh:", len(errors), "errors; old snapshots retained if present")
    print("Snapshots:", len(output["items"]))
    print("Missing / unknown after refresh:", sum(key not in existing for key in ids))
    if args.missing_only:
        print("Existing observation timestamps preserved; full daily refresh remains canonical.")

if __name__ == "__main__":
    main()
