"""Generate the public profile directory, profiles, and sitemap from curated data."""
import html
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
        .replace('href="./"', 'href="../index.html"')
        .replace('href="compare/index.html"', 'href="../compare/index.html"')
        .replace('href="free-ai-api/index.html"', 'href="../free-ai-api/index.html"')
        .replace('<a href="tools/index.html">Profiles</a>', '<a href="index.html" aria-current="page">Profiles</a>')
        .replace('href="project-bootstrap/index.html"', 'href="../project-bootstrap/index.html"')
        .replace('href="ecosystem/index.html"', 'href="../ecosystem/index.html"')
        .replace('href="ecosystem/freshness/index.html"', 'href="../ecosystem/freshness/index.html"')
        .replace('href="tools/index.html"', 'href="index.html"')
        .replace('<body>', '<body class="browse-only">')
        .replace('A field guide to open AI tooling', 'Public tool profiles')
        .replace('Find the right tool <em>for the job.</em>', 'Browse the <em>tool directory.</em>')
        .replace('Explore public projects for building agents, improving search, running models locally, and more. Start with a task, then check the source.',
                 'Find a source-linked tool profile and see what to verify before adoption.')
        .replace('for="q"', 'for="search"').replace('id="q"', 'id="search"').replace("$('q')", "$('search')")
        .replace("'tools/'+id", "'./'+id").replace("'compare/index.html?tool=", "'../compare/index.html?tool=").replace("'./data/", "'../data/"))

def profile(nav, x, evidence):
    key = slug(x)
    assert re.fullmatch(r"[a-z0-9_.-]+--[a-z0-9_.-]+", key)
    assert x["url"].startswith("https://github.com/")
    name, description, category, source = (html.escape(x[k], quote=True) for k in ("name", "description", "category", "url"))
    compare_id=quote(x["id"],safe="")
    category_param=quote(x["category"],safe="")
    checked=html.escape(evidence["source_checked_at"] or "Unknown — no matching snapshot")
    root_license=html.escape(evidence["upstream_license"])
    last_push=html.escape(evidence["maintenance_last_push"] or "Unknown")
    archive="Unknown" if evidence["archived"] is None else ("Archived" if evidence["archived"] else "Not marked archived upstream")
    ld=json.dumps({"@context":"https://schema.org","@type":"WebPage","name":x["name"],"description":x["description"],"url":f"{BASE}tools/{key}.html","isBasedOn":x["url"]},ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | Ashegh AI Tool Atlas</title><meta name="description" content="{description}">
<link rel="canonical" href="{BASE}tools/{key}.html"><link rel="stylesheet" href="../assets/atlas.css"><script type="application/ld+json">{ld}</script></head>
<body><a class="skip" href="#content">Skip to content</a>{nav}
<header class="hero dark"><div class="wrap subhero">
<nav class="crumb" aria-label="Breadcrumb"><a href="../index.html">Atlas home</a><span aria-hidden="true">/</span><a href="index.html">Tool profiles</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span></nav>
<p class="eyebrow">{category}</p><h1>{name}</h1><p class="lede">{description}</p>
<div class="actions"><a class="button primary" href="{source}" target="_blank" rel="noopener noreferrer">Open GitHub source <span aria-hidden="true">↗</span></a><a class="button ghost" href="../compare/index.html?tool={compare_id}">Compare this tool</a><a class="button ghost" href="index.html">All profiles</a></div>
</div></header>
<main id="content" class="wrap main document-body detail" tabindex="-1">
<div><section class="notice"><h2>Before you adopt it</h2><ul class="checklist"><li>Inspect the current documentation and release notes.</li><li>Verify the license directly before reuse.</li><li>Review dependencies and security advisories.</li><li>Benchmark on your own hardware and workloads.</li></ul></section>
<section class="notice"><h2>Find related tools</h2><p>Browse the same editorial category. Shared category is not evidence of compatibility.</p><a class="doclink" href="../index.html?category={category_param}#catalogue">Browse this category →</a><br><a class="doclink" href="../compare/index.html">Read comparison guides →</a><br><a class="doclink" href="index.html">Back to tool profiles →</a></section></div>
<section class="notice"><h2>Source evidence | شواهد منبع</h2><p>Public repository source only; not a benchmark, security audit or license review.</p>
<dl class="evidence-grid"><dt>Review scope</dt><dd>Source link verified only</dd><dt>Snapshot checked</dt><dd>{checked}</dd><dt>Upstream root license label</dt><dd>{root_license} (not legal approval)</dd><dt>Repository archive state</dt><dd>{archive}</dd><dt>Last push (upstream)</dt><dd>{last_push}</dd><dt>Deployment / platform / price</dt><dd>Unknown unless separately documented</dd><dt>Runtime / security / license compliance</dt><dd>Not run</dd></dl>
<p class="metadata-line" id="metadata" aria-live="polite">GitHub snapshot: {checked}.</p><p><a class="doclink" href="../data/public_evidence.json">Read public-only evidence JSON →</a><br><a class="doclink" href="../ecosystem/freshness/">Source freshness →</a></p></section>
</main><footer class="wrap foot"><a href="../index.html#catalogue">Back to public catalogue</a> · Source listings are not endorsements.</footer>
<script>
fetch('../data/source_metadata.json').then(r=>{{if(!r.ok)throw Error('unavailable');return r.json()}}).then(d=>{{const x=d.items.find(v=>v.id==={json.dumps(x['id'])});if(!x)return;document.getElementById('metadata').textContent='GitHub snapshot: '+x.checked_at+' · Stars: '+(x.stars??'unknown')+' · SPDX metadata: '+(x.license_spdx||'UNKNOWN')+' · Archived: '+(x.archived??'unknown')}}).catch(()=>{{}});
</script></body></html>"""

def build():
    from build_project_bootstrap import build as build_bootstrap
    from build_ecosystem import build as build_ecosystem
    from build_public_evidence import build as build_public_evidence
    snapshot = build_public_evidence()
    from build_freshness import build as build_freshness
    build_freshness(snapshot)
    evidence = {x["id"]: x for x in snapshot["items"]}
    build_bootstrap()
    build_ecosystem()
    entries = json.loads(DATA.read_text(encoding="utf-8"))["items"]
    ids = [x["id"].lower() for x in entries]
    assert len(ids) == len(set(ids)) and len(entries) >= 24
    OUT.mkdir(exist_ok=True)
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    listing = directory(home)
    nav = re.search(r'<header class="dark top">.*?</header>', listing, re.S).group(0)
    nav = nav.replace('href="#catalogue"', 'href="../index.html#catalogue"')
    (OUT / "index.html").write_text(listing.rstrip("\n") + "\n", encoding="utf-8")
    for x in entries:
        (OUT / (slug(x) + ".html")).write_text(profile(nav, x, evidence[x["id"]]) + "\n", encoding="utf-8")
    routes = ["", "compare/", "compare/agent-frameworks.html", "compare/rag-search.html", "compare/mcp.html", "compare/llm-serving.html", "tools/", "free-ai-api/", "project-bootstrap/", "ecosystem/", "ecosystem/ai-build-guide/", "ecosystem/freshness/"]
    routes += ["tools/" + slug(x) + ".html" for x in entries]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(f"  <url><loc>{BASE}{route}</loc></url>" for route in routes) + "\n</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print("Generated", len(entries), "tool profiles and", len(routes), "sitemap URLs")

if __name__ == "__main__":
    build()
