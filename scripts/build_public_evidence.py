"""Build a strictly allowlisted public evidence snapshot. No network or private input."""
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"github:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
SPDX = re.compile(r"[A-Za-z0-9.+-]{1,45}\Z")
def date(value):
    if not isinstance(value, str) or len(value)>40: return None
    try:
        parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
        return value if parsed.tzinfo is not None else None
    except ValueError: return None

def build_evidence(manifest, metadata):
    rows=manifest["items"]
    snapshots={}
    for candidate in metadata.get("items",[]):
        if not isinstance(candidate,dict): continue
        key=candidate.get("id")
        if isinstance(key,str) and ID.fullmatch(key) and key not in snapshots:
            snapshots[key]=candidate
    result=[]
    seen=set()
    for item in rows:
        ident=item["id"]
        if not ID.fullmatch(ident) or ident.lower() in seen:
            raise ValueError("invalid or duplicate public identity")
        seen.add(ident.lower())
        expected="https://github.com/"+ident[7:].lower()
        if item["url"].rstrip("/").lower()!=expected:
            raise ValueError("public source identity mismatch")
        m=snapshots.get(ident,{})
        if str(m.get("canonical_url","")).rstrip("/").lower()!=expected:
            m={}
        checked=date(m.get("checked_at"))
        license_=m.get("license_spdx") if checked else None
        if not isinstance(license_,str) or not SPDX.fullmatch(license_) or license_ in {"NOASSERTION","UNKNOWN","NONE"}:
            license_="UNKNOWN"
        result.append({
            "id":ident, "source_url":item["url"], "scope":"repository_metadata",
            "review_state":"SOURCE_LINK_VERIFIED_ONLY",
            "source_checked_at":checked,
            "metadata_status":"GITHUB_METADATA_ONLY" if checked else "UNKNOWN",
            "upstream_license":license_,
            "archived":m.get("archived") if checked and isinstance(m.get("archived"),bool) else None,
            "maintenance_last_push":date(m.get("last_push")) if checked else None,
            "deployment":"UNKNOWN","platform":"UNKNOWN","price":"UNKNOWN",
            "runtime":"NOT_RUN","security":"NOT_RUN","license_compliance":"NOT_RUN"
        })
    return {"schema_version":"1.0","scope":"PUBLIC_ALLOWLIST_ONLY",
            "note":"Source-link review and GitHub upstream metadata only; dates are not a runtime, security or legal audit.",
            "items":result}

def build():
    manifest=json.loads((ROOT/"data/public_examples.json").read_text(encoding="utf-8"))
    try: snapshots=json.loads((ROOT/"data/source_metadata.json").read_text(encoding="utf-8"))
    except (OSError,ValueError): snapshots={}
    if not isinstance(snapshots,dict) or not isinstance(snapshots.get("items",[]),list): snapshots={}
    evidence=build_evidence(manifest,snapshots)
    path=ROOT/"data/public_evidence.json"
    path.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return evidence

if __name__=="__main__": print("Public evidence records:",len(build()["items"]))
