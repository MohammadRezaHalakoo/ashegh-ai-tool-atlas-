"""Read-only, keyless discovery. Never call inference or promote a model."""
import json
import re
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/free_ai_api_discovery_candidates.json"
MODELS = "https://models.dev/api.json"
ROUTER = "https://openrouter.ai/api/v1/models"
COMMUNITY = "https://raw.githubusercontent.com/open-free-llm-api/awesome-freellm-apis/main/status.json"
MAX_BYTES = 32 * 1024 * 1024
SAFE_ID = re.compile(r"[A-Za-z0-9._:/@+-]{1,200}\Z")

def safe_id(value):
    return isinstance(value, str) and SAFE_ID.fullmatch(value) is not None

def zero(value):
    if value is None or isinstance(value, bool):
        return False
    try:
        return Decimal(str(value)) == 0
    except (InvalidOperation, ValueError):
        return False

def read_source(url):
    # Fixed allowlist, no account headers, no user data, GET only.
    if url not in (MODELS, ROUTER, COMMUNITY):
        raise ValueError("unapproved source")
    req = urllib.request.Request(url, headers={"Accept":"application/json","User-Agent":"atlas-free-api-metadata-watch"}, method="GET")
    with urllib.request.urlopen(req, timeout=30) as response:
        if response.geturl() != url:
            raise ValueError("redirected source")
        content = response.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("source exceeds bounded size")
    return json.loads(content)

def candidate(provider, model, source):
    return {"id": provider + ":" + model, "provider":provider, "model_id":model,
            "source_url":source, "state":"DISCOVERED_UNREVIEWED",
            "runtime_status":"NOT_RUN", "approved_for_execution":False,
            "note":"Reported zero input/output price; account, other charges, privacy and capability require official review."}

def modalities(values):
    allowed = {"text", "image", "audio", "video", "pdf", "file"}
    return sorted({v for v in values if isinstance(v, str) and v in allowed}) if isinstance(values, list) else None

def collect(models, router, community, curated=None):
    if not isinstance(models, dict) or not models:
        raise ValueError("unexpected models.dev schema")
    rows = {}
    seen_model_objects = 0
    for provider, value in models.items():
        if not safe_id(provider) or not isinstance(value, dict):
            continue
        model_map = value.get("models")
        if not isinstance(model_map, dict):
            continue
        for model, detail in model_map.items():
            if not safe_id(model) or not isinstance(detail, dict):
                continue
            seen_model_objects += 1
            cost = detail.get("cost")
            if isinstance(cost, dict) and zero(cost.get("input")) and zero(cost.get("output")):
                c = candidate(provider, model, MODELS)
                c["reported_input_modalities"] = modalities(detail.get("modalities", {}).get("input") if isinstance(detail.get("modalities"), dict) else None)
                c["reported_tool_calling"] = detail.get("tool_call") if type(detail.get("tool_call")) is bool else None
                rows[c["id"]] = c
    if not seen_model_objects:
        raise ValueError("no valid model objects")
    if not isinstance(router, dict) or not isinstance(router.get("data"), list) or not router["data"]:
        raise ValueError("unexpected OpenRouter schema")
    for item in router["data"]:
        if not isinstance(item, dict):
            continue
        model = item.get("id")
        pricing = item.get("pricing")
        if safe_id(model) and model.endswith(":free") and isinstance(pricing, dict) and zero(pricing.get("prompt")) and zero(pricing.get("completion")):
            c = candidate("openrouter", model, ROUTER)
            arch = item.get("architecture")
            c["reported_input_modalities"] = modalities(arch.get("input_modalities") if isinstance(arch, dict) else None)
            params = item.get("supported_parameters")
            c["reported_tool_calling"] = "tools" in params if isinstance(params, list) else None
            rows[c["id"]] = c
    if not isinstance(community, dict) or not isinstance(community.get("providers"), list) or not community["providers"]:
        raise ValueError("unexpected FreeLLM schema")
    providers = {}
    for item in community["providers"]:
        if not isinstance(item, dict):
            continue
        slug = item.get("slug")
        count = item.get("free_models_count")
        if safe_id(slug) and type(count) is int and count >= 0:
            providers[slug] = {"id":slug, "reported_model_count":count, "source_url":COMMUNITY,
                               "state":"COMMUNITY_REPORT_ONLY", "approved_for_execution":False}
    if not providers:
        raise ValueError("no valid community provider rows")
    known = {m["id"] for m in (curated or {}).get("models", [])}
    # Reconciliation by exact provider and model ID only; no weight/alias guesses.
    matches = sorted(known.intersection(rows))
    missing = sorted(k for k in known if k.startswith("openrouter:") and k.endswith(":free") and k not in rows)
    return {"schema_version":"1.0", "reviewed_matches":matches, "recheck_required":missing, "state":"METADATA_ONLY", "checked_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source_catalog_date":community.get("catalog_updated_at") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(community.get("catalog_updated_at"))) else None,
            "models":sorted((r for k,r in rows.items() if k not in known),key=lambda x:x["id"]), "provider_reports":sorted(providers.values(),key=lambda x:x["id"]),
            "policy":"No automatic promotion, activation, account access, inference, or free-price guarantee."}

def main():
    # Entire refresh is atomic: any source/format failure preserves the previous queue.
    curated = json.loads((ROOT / "data/free_ai_model_api.json").read_text(encoding="utf-8"))
    result = collect(read_source(MODELS), read_source(ROUTER), read_source(COMMUNITY), curated)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    tmp.replace(OUT)
    print("Metadata-only candidates:", len(result["models"]), "provider reports:", len(result["provider_reports"]))

if __name__ == "__main__":
    main()
