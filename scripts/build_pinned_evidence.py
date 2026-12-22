"""Build a deterministic public-only sidecar from reviewed receipts; no network."""
import json,re
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import quote,unquote,urlsplit
ROOT=Path(__file__).resolve().parents[1]
ID=re.compile(r"github:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
SHA=re.compile(r"[0-9a-fA-F]{40}\Z")
DATE=re.compile(r"20\d\d-\d\d-\d\d")
SAFE_PATH=re.compile(r"[A-Za-z0-9._ /()+@,-]{1,240}\Z")
SAFE_LABEL=re.compile(r"[A-Za-z0-9 .,+()/;:_-]{1,160}\Z")
POSITIVE={"ALREADY_LISTED","ADDED_REFERENCE","PROFILE_UPDATED","CURATED_SOURCE_LINK_ONLY","CATALOGUED_SOURCE_LINK_ONLY","ALREADY_CATALOGUED","DUPLICATE_PRIOR_ADDED_REFERENCE","COMPONENT_REFERENCE"}
STATUS_KEYS=("public","decision","outcome","public_disposition")
def valid_path(path):
    return isinstance(path,str) and SAFE_PATH.fullmatch(path) and all(x not in {"",".",".."} for x in path.split("/"))
def repo_path(url):
    if not isinstance(url,str):return None
    p=urlsplit(url)
    if p.scheme!="https" or p.netloc.lower()!="github.com" or p.query or p.fragment:return None
    s=p.path.strip("/").split("/")
    return "/".join(s) if len(s)==2 else None
def digest(value):
    return value.lower() if isinstance(value,str) and SHA.fullmatch(value) else None
def documents(record):
    for key in ("evidence","source_documents","root_license_files"):
        seq=record.get(key)
        if isinstance(seq,list):yield from (x for x in seq if isinstance(x,dict))
    for key in ("readme","documentation","root_terms"):
        value=record.get(key)
        if isinstance(value,dict):yield value
    if record.get("readme_path") and record.get("readme_blob"):
        yield {"path":record["readme_path"],"blob":record["readme_blob"]}
    if record.get("license_path") and record.get("license_blob"):
        yield {"path":record["license_path"],"blob":record["license_blob"]}
def kind(path):
    lower=path.lower(); filename=lower.rsplit("/",1)[-1]; root="/" not in path
    if root and re.fullmatch(r"(?:license|licence|copying|copyright|notice)(?:[._-].+)?",filename):return "root_terms_file"
    if (root and filename.startswith("readme")) or lower.startswith("docs/"):return "documentation"
    return "other_root_document" if root else "component_document"
def evidence_row(doc,repo,pin):
    path=doc.get("path")
    if not valid_path(path):return None
    vals={digest(doc.get(k)) for k in ("sha","blob","blob_sha") if k in doc}
    if len(vals)!=1 or None in vals:return None
    sha=next(iter(vals));url=f"https://github.com/{repo}/blob/{pin}/{quote(path,safe='/')}"
    given=doc.get("url")
    if given is not None:
        if not isinstance(given,str):return None
        p=urlsplit(given);parts=unquote(p.path).lstrip("/").split("/",4)
        if p.scheme!="https" or p.netloc.lower()!="github.com" or p.query or p.fragment or len(parts)!=5:return None
        if "/".join(parts[:2]).lower()!=repo.lower() or parts[2]!="blob" or parts[3].lower()!=pin or parts[4]!=path:return None
    return {"kind":kind(path),"path":path,"url":url,"blob_sha":sha}
def root_labels(record):
    labels=set()
    for key in ("root_terms","observed_root_terms","observed_root_license","root_license","license_label","root_license_metadata"):
        value=record.get(key)
        if isinstance(value,dict):value=value.get("identification")
        if isinstance(value,str) and SAFE_LABEL.fullmatch(value) and value.upper() not in {"NONE","UNKNOWN","NOASSERTION"}:labels.add(value)
    return labels
def rows_of(doc):
    if not isinstance(doc,dict):raise ValueError("invalid receipt")
    for key in ("records","new_profiles"):
        value=doc.get(key)
        if isinstance(value,list):yield from (x for x in value if isinstance(x,dict))
    if isinstance(doc.get("record"),dict):yield doc["record"]
    if isinstance(doc.get("id"),str):yield doc
def build_sidecar(manifest,receipts):
    known={}
    for record in manifest["items"]:
        ident=record["id"];repo=repo_path(record.get("url"))
        if not ID.fullmatch(ident) or not repo or repo.lower()!=ident[7:].lower() or ident.lower() in known:raise ValueError("invalid or duplicate public identity")
        known[ident.lower()]=(ident,repo)
    stats=Counter({k:0 for k in ("conflicting_paths","rejected_pin_collisions","identity_mismatch","invalid_document_candidates","no_valid_pinned_documents","multiple_reported_root_labels","runtime_scope_rejected")});by_id=defaultdict(dict)
    for filename,doc in sorted(receipts.items()):
        stats["receipts"]+=1;dates=DATE.findall(filename)
        date=next((str(doc[k]) for k in ("date_utc","date","review_date") if isinstance(doc.get(k),str) and DATE.fullmatch(doc[k])),dates[0] if dates else None)
        for record in rows_of(doc):
            stats["receipt_rows"]+=1;ident=record.get("id")
            if not isinstance(ident,str) or ident.lower() not in known:stats["non_catalogue_rows"]+=1;continue
            key=ident.lower();ident,repo=known[key];statuses=[record[k] for k in STATUS_KEYS if k in record]
            if any(not isinstance(s,str) or s not in POSITIVE for s in statuses):stats["negative_or_unknown_disposition"]+=1;continue
            if record.get("runtime")!="NOT_RUN":stats["runtime_scope_rejected"]+=1;continue
            pins={digest(record.get(k)) for k in ("source_pin","revision","upstream_commit") if k in record}
            if not pins or None in pins or len(pins)!=1:stats["missing_or_invalid_pin"]+=1;continue
            pin=next(iter(pins));explicit=record.get("canonical_repository")
            identity_ok=(explicit is None or isinstance(explicit,str) and explicit.lower()==repo.lower())
            for field in ("url","public_source","source"):
                if field in record and isinstance(record[field],str):
                    r=repo_path(record[field])
                    if r is None or r.lower()!=repo.lower():identity_ok=False
            if not identity_ok:stats["identity_mismatch"]+=1;continue
            docs=[]
            for candidate in documents(record):
                entry=evidence_row(candidate,repo,pin)
                if entry:docs.append(entry)
                else:stats["invalid_document_candidates"]+=1
            if not docs:stats["no_valid_pinned_documents"]+=1;continue
            bucket=by_id[key].setdefault(pin,{"docs":defaultdict(set),"dates":set(),"receipts":set(),"labels":set()})
            for entry in docs:bucket["docs"][entry["path"]].add(entry["blob_sha"])
            if date:bucket["dates"].add(date)
            bucket["receipts"].add(filename)
            if any(d["kind"]=="root_terms_file" for d in docs):bucket["labels"].update(root_labels(record))
            stats["accepted_receipt_rows"]+=1
    items=[]
    for key,pins in sorted(by_id.items()):
        ident,repo=known[key];candidates=[]
        for pin,bucket in sorted(pins.items()):
            collisions=sum(len(values)>1 for values in bucket["docs"].values())
            if collisions:stats["conflicting_paths"]+=collisions;stats["rejected_pin_collisions"]+=1;continue
            files=[evidence_row({"path":path,"sha":next(iter(values))},repo,pin) for path,values in sorted(bucket["docs"].items())]
            date=max(bucket["dates"],default="");candidates.append((date,len(files),pin,bucket,files))
        if not candidates:continue
        date,_,pin,bucket,files=max(candidates,key=lambda x:(x[0],x[1],x[2]))
        root_files=[d for d in files if d["kind"]=="root_terms_file"];documentation=[d for d in files if d["kind"]=="documentation"];other=[d for d in files if d["kind"] not in {"root_terms_file","documentation"}];labels=sorted(bucket["labels"])
        if len(labels)>1:stats["multiple_reported_root_labels"]+=1
        if len(candidates)>1:stats["multiple_valid_revisions"]+=1
        items.append({"id":ident,"source_pin":pin,"receipt_date":date or None,"receipts":sorted(bucket["receipts"]),
            "documentation":documentation,"root_terms":{"status":"PINNED_ROOT_FILE_RECORDED" if root_files else "NO_PINNED_ROOT_FILE","label":labels[0] if len(labels)==1 else None,"reported_labels":labels,"files":root_files,"scope":"ROOT_FILE_ONLY_NOT_LICENSE_COMPLIANCE"},"other_evidence":other,"other_valid_pins":sorted(x[2] for x in candidates if x[2]!=pin),"model_dependency_license_scope":"NOT_REVIEWED","runtime":"NOT_RUN","security":"NOT_RUN","license_compliance":"NOT_RUN"})
    coverage={"public_catalogue":len(known),"pinned_records":len(items),"pinned_documentation":sum(bool(x["documentation"]) for x in items),"pinned_root_terms":sum(bool(x["root_terms"]["files"]) for x in items),"single_reported_root_label":sum(x["root_terms"]["label"] is not None for x in items),"without_pinned_records":len(known)-len(items)}
    return {"schema_version":"1.0","scope":"PUBLIC_RECEIPTS_ONLY","note":"Historical receipt evidence at selected recorded revisions only. Labels are recorded observations, not license compliance, security review, model or dependency rights, or runtime testing.","coverage":coverage,"receipt_dispositions":dict(sorted(stats.items())),"items":items}
def build():
    manifest=json.loads((ROOT/"data/public_examples.json").read_text(encoding="utf-8"))
    receipts={p.name:json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT/"docs/reviews").glob("*.json"))}
    sidecar=build_sidecar(manifest,receipts)
    (ROOT/"data/public_pinned_evidence.json").write_text(json.dumps(sidecar,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return sidecar
if __name__=="__main__":
    result=build();print(json.dumps({"coverage":result["coverage"],"receipt_dispositions":result["receipt_dispositions"]},indent=2))
