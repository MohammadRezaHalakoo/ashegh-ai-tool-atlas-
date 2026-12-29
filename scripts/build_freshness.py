"""Generate a public snapshot report, not historical growth or runtime acceptance."""
import html
from collections import Counter
import json
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
BASE="https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/"

def build(evidence):
    manifest=json.loads((ROOT/"data/public_examples.json").read_text())["items"]
    names={x["id"]:x["name"] for x in manifest}
    rows=evidence["items"]
    observed=[x for x in rows if x["source_checked_at"]]
    dates=Counter(v["source_checked_at"][:10] for v in observed)
    date_summary="".join(f"<li>{day}: {n} metadata snapshots</li>" for day,n in sorted(dates.items(),reverse=True))
    archived=[x for x in observed if x["archived"] is True]
    latest=sorted(observed,key=lambda x:x["source_checked_at"],reverse=True)[:20]
    def esc(x):return html.escape(str(x),quote=True)
    cards=[]
    for item in latest:
        slug=item["id"][7:].replace("/","--").lower()
        cards.append(f'<article class="card"><h3><a href="../../tools/{esc(slug)}.html">{esc(names[item["id"]])}</a></h3><p>Metadata checked: {esc(item["source_checked_at"])}</p><p>Upstream push: {esc(item["maintenance_last_push"] or "Unknown")}</p><p>Archive: {esc(item["archived"] if item["archived"] is not None else "Unknown")}; upstream label: {esc(item["upstream_license"])}</p><a class="doclink" href="{esc(item["source_url"])}">Public source →</a></article>')
    target=ROOT/"ecosystem/freshness/index.html";target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Source freshness | Ashegh AI Tool Atlas</title><meta name="description" content="Public source snapshot dates and missing metadata; not runtime testing."><link rel="canonical" href="{BASE}ecosystem/freshness/"><link rel="stylesheet" href="../../assets/atlas.css"><link rel="stylesheet" href="../../assets/atlas-classic.css"><script defer src="../../assets/atlas-classic.js"></script></head>
<body><a class="skip" href="#content">Skip to content</a><header class="dark top"><div class="wrap nav"><a class="brand" href="../../index.html">Ashegh AI Tool Atlas</a><nav class="navlinks" aria-label="Site navigation"><a href="../../index.html#catalogue">Catalogue</a><a href="../../compare/index.html">Compare</a><a href="../../tools/index.html">Profiles</a><a href="../../project-bootstrap/index.html">Project Bootstrap</a><a href="../index.html">Ecosystem</a></nav></div></header>
<header class="hero dark"><div class="wrap subhero"><p class="eyebrow">Public evidence snapshot</p><h1>Source freshness | تازگی منابع</h1><p class="lede">Metadata dates indicate source observations, not a security review, historical growth chart or tested runtime.</p></div></header><main class="wrap main" id="content" tabindex="-1"><section class="grid"><article class="card"><h3>{len(rows)} public references</h3></article><article class="card"><h3>{len(observed)} metadata snapshots</h3></article><article class="card"><h3>{len(rows)-len(observed)} missing / unknown</h3><p>{len(archived)} marked archived upstream in this snapshot.</p></article></section><section class="notice"><h2>Observation coverage by recorded date</h2><p>These are metadata check dates, not update dates or evidence of current quality.</p><ul>{date_summary or "<li>No dated source checks</li>"}</ul></section><section class="notice" id="freshness-checks"><h2>Most recent 20 source checks</h2><p>Sorted by observation date; a recent upstream push does not establish ongoing maintenance or quality. No historical growth is inferred.</p><label for="freshness-query" data-classic-en="Filter recent checks" data-classic-fa="فیلتر بررسی‌های اخیر">Filter recent checks</label><input id="freshness-query" type="search" autocomplete="off"><p id="freshness-match" role="status"></p><div class="grid">{''.join(cards)}</div></section><section class="notice"><h2>Contribute an evidence-backed correction</h2><p>Include the canonical public source URL, exact version or date, scope, and claim to check. Do not include keys, private records or personal data. Corrections enter review, not automatic publication.</p><a class="doclink" href="https://github.com/MohammadRezaHalakoo/ashegh-ai-tool-atlas-/issues/new?template=tool-suggestion.yml">Open public contribution form →</a><br><a class="doclink" href="../../data/public_evidence.json">Versioned public evidence JSON →</a></section></main><footer class="wrap foot"><a href="../index.html">Back to ecosystem</a></footer></body></html>\n""",encoding="utf-8")
    return target
