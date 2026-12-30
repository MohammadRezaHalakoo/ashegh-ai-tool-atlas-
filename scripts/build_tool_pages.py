"""Generate the public profile directory, profiles, and sitemap from curated data."""
import html
from collections import Counter
import json
import re
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/public_examples.json"
OUT = ROOT / "tools"
BASE = "https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/"

def slug(item):
    return item["id"].removeprefix("github:").replace("/", "--").lower()

def directory(home):
    return (home.replace(
        '<title>Ashegh AI Tool Atlas | Discover and Compare AI Tools</title>',
        '<title>Browse AI tools | Ashegh AI Tool Atlas</title>')
        .replace(f'<link rel="canonical" href="{BASE}">', f'<link rel="canonical" href="{BASE}tools/">')
        .replace('href="assets/atlas.css"', 'href="../assets/atlas.css"')
        .replace('src="assets/atlas-public-metadata.js"', 'src="../assets/atlas-public-metadata.js"')
        .replace('href="./"', 'href="../index.html"')
        .replace('href="compare/index.html"', 'href="../compare/index.html"')
        .replace('href="free-ai-api/index.html"', 'href="../free-ai-api/index.html"')
        .replace('href="semantic/index.html"', 'href="../semantic/index.html"')
        .replace('<a data-entry-link href="tools/index.html">Profiles</a>', '<a data-entry-link href="index.html" aria-current="page">Profiles</a>')
        .replace('href="project-bootstrap/index.html"', 'href="../project-bootstrap/index.html"')
        .replace('href="ecosystem/index.html"', 'href="../ecosystem/index.html"')
        .replace('href="ecosystem/freshness/index.html"', 'href="../ecosystem/freshness/index.html"')
        .replace('href="ecosystem/topics/index.html"', 'href="../ecosystem/topics/index.html"')
        .replace('href="tools/index.html"', 'href="index.html"')
        .replace('href="tools/index.html#catalogue"', 'href="#catalogue"')
        .replace('href="tools/index.html?', 'href="index.html?')
        .replace('action="tools/index.html"', 'action="index.html"')
        .replace('href="ecosystem/ai-build-guide/index.html"', 'href="../ecosystem/ai-build-guide/index.html"')
        .replace('<section id="home-guide"', '<section hidden id="home-guide"')
        .replace('<body>', '<body class="browse-only">')
        .replace('class="skip" href="#home-guide"', 'class="skip" href="#catalogue"')
        .replace('A field guide to open AI tooling', 'Public tool profiles')
        .replace('Find the right tool <em>for the job.</em>', 'Browse the <em>tool directory.</em>')
        .replace('Explore public projects for building agents, improving search, running models locally, and more. Start with a task, then check the source.',
                 'Find a source-linked tool profile and see what to verify before adoption.')
        .replace('for="q"', 'for="search"').replace('id="q"', 'id="search"').replace("$('q')", "$('search')")
        .replace("'tools/'+id", "'./'+id").replace("'compare/index.html?tool=", "'../compare/index.html?tool=").replace("'./data/", "'../data/"))

def _public_claims(entries, allowed):
    """Validate allowlisted claims and source pointers before rendering."""
    from urllib.parse import urlsplit
    out={}
    for entry in entries:
        ident=entry.get("id")
        if ident not in allowed or ident in out:
            raise ValueError("documented claim identity not in unique public allowlist")
        pin=entry.get("source_pin","")
        if not re.fullmatch(r"[a-f0-9]{40}",pin) or entry.get("review_state")!="PINNED_PUBLIC_DOCUMENTATION_ONLY":
            raise ValueError("unverified documented claim pin")
        repo=ident[7:].lower()
        def evidence_url(url,blob):
            u=urlsplit(url or "")
            return u.scheme=="https" and u.netloc.lower()=="github.com" and not u.query and not u.fragment and u.path.lower().startswith("/"+repo+"/blob/"+pin+"/") and re.fullmatch(r"[a-f0-9]{40}",blob or "") is not None
        seen=set()
        for claim in entry["claims"]:
            field=claim.get("field")
            if field in seen or field not in {"capability","deployment","platform","requirements","hardware","model_family","limitations","license_scope","version_note","maintenance_note"}:
                raise ValueError("unknown or duplicate claim type")
            seen.add(field)
            if claim.get("claim_type")!="UPSTREAM_DOCUMENTATION_SUMMARY" or claim.get("independent_runtime")!="NOT_RUN" or not evidence_url(claim.get("source_url"),claim.get("blob_sha")):
                raise ValueError("claim evidence invalid")
        terms=entry["root_terms"]
        if terms.get("status")!="EXCERPT_READ_NOT_LEGAL_AUDIT" or not evidence_url(terms.get("url"),terms.get("blob_sha")):
            raise ValueError("invalid root terms claim")
        out[ident]=entry
    return out

def build_facet_index(snapshot,pins,claims):
    """Small public-only search facet projection; facts stay on profile pages."""
    result=[]
    for evidence in snapshot["items"]:
        ident=evidence["id"];entry=claims.get(ident)
        data={c["field"]:c["value"].lower() for c in entry["claims"]} if entry else {}
        deploy=data.get("deployment","");platform=data.get("platform","")
        d=[];p=[]
        if re.search(r"local|self.host|on.device",deploy):d.append("local")
        if re.search(r"server|serving",deploy):d.append("server")
        if re.search(r"cloud|hosted services|commercial hosted",deploy):d.append("cloud")
        for term,pattern in (("linux",r"linux"),("windows",r"windows"),("macos",r"macos|apple"),("docker",r"docker")):
            if re.search(pattern,platform):p.append(term)
        result.append({"id":ident,"pinned":ident in pins or ident in claims,"documented":ident in claims,"deploy":d,"platform":p})
    data={"schema_version":"1.0","scope":"PUBLIC_DOCUMENTATION_FACETS_ONLY","items":result}
    (ROOT/"data/public_facet_index.json").write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    return data

def _source_panel(pinned,claims,evidence):
    esc=lambda x:html.escape(str(x),quote=True)
    if pinned:
        docs=pinned["documentation"]
        roots=pinned["root_terms"]["files"]
        items=[]
        for item in (docs+roots+pinned["other_evidence"]):
            items.append(f'<li><a href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer">{esc(item["path"])}</a> · {esc(item["kind"])} · {esc(item["blob_sha"][:12])}…</li>')
        history=f'<p>Recorded revision <code>{esc(pinned["source_pin"])}</code>; receipt date {esc(pinned["receipt_date"] or "Unknown")}. Other recorded revisions: {len(pinned["other_valid_pins"])}. Historical pin does not prove current source safety.</p>'
        pinned_html=history+'<ul class="checklist">'+''.join(items)+'</ul>'
        root_label=pinned["root_terms"]["label"] or "Unresolved / unknown"
        pinned_html+=f'<p>Recorded root label: {esc(root_label)}. Dependency/model/data rights not reviewed.</p>'
    else:
        pinned_html='<p>No validated pinned public receipt is recorded for this item yet. Source link only.</p>'
    fields=[("capability","Documented purpose"),("deployment","Deployment mode"),("platform","Platform"),("model_family","Model family"),("requirements","Dependencies / prerequisites"),("hardware","Hardware / resources"),("license_scope","License scope"),("version_note","Documented release note"),("maintenance_note","Maintenance scope"),("limitations","Limitations")]
    claim_map={x["field"]:x for x in claims["claims"]} if claims else {}
    extra=[]
    for key,label in fields:
        c=claim_map.get(key)
        if c:extra.append(f'<dt>{esc(label)}</dt><dd>{esc(c["value"])} <a href="{esc(c["source_url"])}" target="_blank" rel="noopener noreferrer">Source</a></dd>')
        else:extra.append(f'<dt>{esc(label)}</dt><dd>Unknown — not reviewed in this claim scope</dd>')
    claim_note=(f'<p>Documentation snapshot: {esc(claims["source_checked_date"])} · revision <code>{esc(claims["source_pin"])}</code>. All entries are upstream documentation summaries, not independently tested.</p><p><a href="{esc(claims["root_terms"]["url"])}" target="_blank" rel="noopener noreferrer">Root terms excerpt source</a> · upstream root label {esc(claims["root_license_label"])}; not a legal audit.</p>' if claims else '<p>No per-field documentation claim review has yet been recorded. Do not infer missing properties from category.</p>')
    timeline=[]
    if pinned and pinned.get("receipt_date"):timeline.append(("Pinned receipt date",pinned["receipt_date"]))
    if claims:timeline.append(("Documentation reviewed",claims["source_checked_date"]))
    if evidence.get("source_checked_at"):timeline.append(("GitHub metadata checked",evidence["source_checked_at"]))
    if evidence.get("maintenance_last_push"):timeline.append(("Upstream latest push at snapshot",evidence["maintenance_last_push"]))
    date_rows="".join(f'<li>{esc(k)}: <time>{esc(v)}</time></li>' for k,v in sorted(timeline,key=lambda v:v[1],reverse=True))
    return f'<section class="notice"><h2>Pinned source documents | مدارک پین‌شده</h2>{pinned_html}</section><section class="notice"><h2>Documented characteristics | مشخصات مستند</h2>{claim_note}<dl class="evidence-grid">{"".join(extra)}</dl><p>Runtime, security, pricing entitlement and license compliance remain NOT_RUN/UNKNOWN.</p></section><section class="notice"><h2>Recorded evidence history | تاریخچه شواهد</h2><p>Distinct observed events, not historical growth or verified release timeline.</p><ul class="checklist">{date_rows or "<li>No dated evidence recorded.</li>"}</ul></section>'

def profile(nav, x, evidence, pinned=None, claims=None, disambiguate=False):
    key = slug(x)
    assert re.fullmatch(r"[a-z0-9_.-]+--[a-z0-9_.-]+", key)
    assert x["url"].startswith("https://github.com/")
    name, description, category, source = (html.escape(x[k], quote=True) for k in ("name", "description", "category", "url"))
    identity=html.escape(x["id"][7:], quote=True)
    title=name+(" · "+identity if disambiguate else "")
    identity_line=f'<p class="meta" dir="ltr">{identity}</p>' if disambiguate else ""
    compare_id=quote(x["id"],safe="")
    category_param=quote(x["category"],safe="")
    checked=html.escape(evidence["source_checked_at"] or "Unknown — no matching snapshot")
    root_license=html.escape(evidence["upstream_license"])
    last_push=html.escape(evidence["maintenance_last_push"] or "Unknown")
    archive="Unknown" if evidence["archived"] is None else ("Archived" if evidence["archived"] else "Not marked archived upstream")
    ld=json.dumps({"@context":"https://schema.org","@type":"WebPage","name":x["name"],"description":x["description"],"url":f"{BASE}tools/{key}.html","isBasedOn":x["url"]},ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Ashegh AI Tool Atlas</title><meta name="description" content="{description}">
<link rel="canonical" href="{BASE}tools/{key}.html"><link rel="stylesheet" href="../assets/atlas.css"><script type="application/ld+json">{ld}</script></head>
<body><a class="skip" href="#content">Skip to content</a>{nav}
<header class="hero dark"><div class="wrap subhero">
<nav class="crumb" aria-label="Breadcrumb"><a href="../index.html">Atlas home</a><span aria-hidden="true">/</span><a href="index.html">Tool profiles</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span></nav>
<p class="eyebrow">{category}</p><h1>{name}</h1>{identity_line}<p class="lede">{description}</p>
<div class="actions"><a class="button primary" href="{source}" target="_blank" rel="noopener noreferrer">Open GitHub source <span aria-hidden="true">↗</span></a><a class="button ghost" href="../compare/index.html?tool={compare_id}">Compare this tool</a><a class="button ghost" href="index.html">All profiles</a></div>
</div></header>
<main id="content" class="wrap main document-body detail" tabindex="-1">
<div><section class="notice"><h2>Before you adopt it</h2><ul class="checklist"><li>Inspect the current documentation and release notes.</li><li>Verify the license directly before reuse.</li><li>Review dependencies and security advisories.</li><li>Benchmark on your own hardware and workloads.</li></ul></section>
<section class="notice"><h2>Find related tools</h2><p>Browse the same editorial category. Shared category is not evidence of compatibility.</p><a class="doclink" href="../index.html?category={category_param}#catalogue">Browse this category →</a><br><a class="doclink" href="../compare/index.html">Read comparison guides →</a><br><a class="doclink" href="index.html">Back to tool profiles →</a></section></div>
<section class="notice"><h2>Source evidence | شواهد منبع</h2><p>Public repository source only; not a benchmark, security audit or license review.</p>
<dl class="evidence-grid"><dt>Review scope</dt><dd>Source link verified only</dd><dt>Snapshot checked</dt><dd>{checked}</dd><dt>Upstream root license label</dt><dd>{root_license} (not legal approval)</dd><dt>Repository archive state</dt><dd>{archive}</dd><dt>Last push (upstream)</dt><dd>{last_push}</dd><dt>Deployment / platform / price</dt><dd>Unknown unless separately documented</dd><dt>Runtime / security / license compliance</dt><dd>Not run</dd></dl>
<p class="metadata-line" id="metadata" aria-live="polite">GitHub snapshot: {checked}.</p><p><a class="doclink" href="../data/public_evidence.json">Read public-only evidence JSON →</a><br><a class="doclink" href="../ecosystem/freshness/">Source freshness →</a><br><a class="doclink" href="../data/public_pinned_evidence.json">Pinned public receipts JSON →</a><br><a class="doclink" href="../data/public_documented_claims.json">Documented claims JSON →</a></p></section>
{_source_panel(pinned,claims,evidence)}
</main><footer class="wrap foot"><a href="../index.html#catalogue">Back to public catalogue</a> · Source listings are not endorsements.</footer>
<script src="../assets/atlas-public-metadata.js"></script>
<script>
fetch('../data/source_metadata.json').then(r=>{{if(!r.ok)throw Error('unavailable');return r.json()}}).then(d=>{{const key={json.dumps(x['id'])};const x=globalThis.AtlasPublicMetadata?.index([{{id:key}}],d.items).get(key);if(!x)return;document.getElementById('metadata').textContent='GitHub snapshot: '+x.checked_at+' · Stars: '+(x.stars??'unknown')+' · SPDX metadata: '+(x.license_spdx||'UNKNOWN')+' · Archived: '+(x.archived??'unknown')}}).catch(()=>{{}});
</script></body></html>"""

def build():
    from build_project_bootstrap import build as build_bootstrap
    from build_ecosystem import build as build_ecosystem
    from build_public_evidence import build as build_public_evidence
    snapshot = build_public_evidence()
    from build_pinned_evidence import build as build_pinned_evidence
    pin_snapshot = {v["id"]:v for v in build_pinned_evidence()["items"]}
    allowed = {x["id"] for x in snapshot["items"]}
    claims = _public_claims(json.loads((ROOT/"data/public_documented_claims.json").read_text(encoding="utf-8"))["items"],allowed)
    from build_freshness import build as build_freshness
    build_freshness(snapshot)
    build_facet_index(snapshot,pin_snapshot,claims)
    from build_discovery_studio import build as build_discovery_studio
    build_discovery_studio()
    evidence = {x["id"]: x for x in snapshot["items"]}
    build_bootstrap()
    build_ecosystem()
    from build_topic_guides import build as build_topics
    build_topics()
    entries = json.loads(DATA.read_text(encoding="utf-8"))["items"]
    ids = [x["id"].lower() for x in entries]
    assert len(ids) == len(set(ids)) and len(entries) >= 24
    OUT.mkdir(exist_ok=True)
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    listing = directory(home)
    nav = re.search(r'<header class="dark top">.*?</header>', listing, re.S).group(0)
    nav = nav.replace('href="#catalogue"', 'href="../index.html#catalogue"')
    (OUT / "index.html").write_text(listing.rstrip("\n") + "\n", encoding="utf-8")
    title_counts=Counter(x["name"].strip().casefold() for x in entries)
    for x in entries:
        (OUT / (slug(x) + ".html")).write_text(profile(nav, x, evidence[x["id"]], pin_snapshot.get(x["id"]), claims.get(x["id"]), title_counts[x["name"].strip().casefold()]>1) + "\n", encoding="utf-8")
    routes = ["", "compare/", "compare/agent-frameworks.html", "compare/rag-search.html", "compare/mcp.html", "compare/llm-serving.html", "tools/", "free-ai-api/", "project-bootstrap/", "ecosystem/", "ecosystem/ai-build-guide/", "ecosystem/freshness/", "ecosystem/graph/", "ecosystem/topics/", "ecosystem/fa-guide.html"]
    if (ROOT/"semantic/index.html").is_file():routes.append("semantic/")
    routes += ["tools/" + slug(x) + ".html" for x in entries]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(f"  <url><loc>{BASE}{route}</loc></url>" for route in routes) + "\n</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print("Generated", len(entries), "tool profiles and", len(routes), "sitemap URLs")

if __name__ == "__main__":
    build()
