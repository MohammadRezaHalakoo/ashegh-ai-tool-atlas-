"""Generate the public ecosystem index from public deployment datasets only."""
import html
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode

ROOT=Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))

def relationship_map(items):
    """Render public catalogue membership only; never infer tool compatibility."""
    esc=html.escape
    from build_tool_pages import slug
    groups={}
    for item in items:
        groups.setdefault(item['category'], []).append(item)
    sorted_groups=sorted(groups.items(),key=lambda pair: pair[0].casefold())
    options=[]
    nodes=[]
    for index,(category,members) in enumerate(sorted_groups,1):
        node_id=f'map-category-{index}'
        options.append(f'<option value="{esc(category,quote=True)}">{esc(category)}</option>')
        children=[]
        for item in sorted(members,key=lambda x:(x['name'].casefold(),x['id'].casefold())):
            public_id=esc(item['id'],quote=True)
            name=esc(item['name'])
            profile=esc('../tools/'+slug(item)+'.html',quote=True)
            children.append(f'<li data-map-tool-id="{public_id}"><a href="{profile}">{name}</a></li>')
        nodes.append(
            f'<details class="notice" id="{node_id}" data-map-category="{esc(category,quote=True)}">'
            f'<summary><strong>{esc(category)}</strong> · <span data-map-count>{len(members)}</span> tools</summary>'
            f'<p><a href="?{esc(urlencode({"category":category}),quote=True)}#relationship-map">Open category map</a>'
            ' · <a href="../tools/?'+esc(urlencode({'category':category}),quote=True)
            +'#catalogue">Catalogue filters</a></p>'
            f'<ul class="checklist" aria-label="{esc(category,quote=True)} tools">{"".join(children)}</ul></details>'
        )
    top=sorted(((category,len(members)) for category,members in groups.items()),key=lambda x:(-x[1],x[0].casefold()))[:6]
    bars=''.join(f'<li><div class="atlas-taxonomy-label"><a href="?{esc(urlencode({"category":cat}),quote=True)}#relationship-map">{esc(cat)}</a><strong>{count}</strong></div><progress class="sr-only" value="{count}" max="{len(items)}" aria-label="{esc(cat,quote=True)} — {count} of {len(items)} catalogue tools">{count}</progress><svg class="atlas-measure" data-atlas-measure viewBox="0 0 1000 10" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect class="atlas-measure-track" width="1000" height="10"/><rect class="atlas-measure-fill" width="{count/len(items)*1000}" height="10"/></svg></li>' for cat,count in top)
    overview=f'<section class="atlas-motion-panel" aria-labelledby="atlas-taxonomy-title"><h2 id="atlas-taxonomy-title">Largest six categories | <span lang="fa" dir="rtl">شش دستهٔ بزرگ‌تر</span></h2><p>{len(items)} unique public tools · {len(groups)} categories. Bars are membership counts relative to the complete catalogue, not adoption or compatibility. <span lang="fa" dir="rtl">میله‌ها فقط تعداد اعضای دسته نسبت به کل کاتالوگ را نشان می‌دهند؛ نه محبوبیت یا سازگاری.</span></p><ul class="atlas-taxonomy-bars">{bars}</ul></section>'
    return f"""<section aria-labelledby="relationship-map" class="notice">
<h2 id="relationship-map">Explore catalogue relationships <span lang="fa" dir="rtl">| نقشهٔ ارتباط دسته‌ها و ابزارها</span></h2>
<p>This map connects each public category to its listed tools. Membership is a catalogue relationship, not integration, compatibility, endorsement, or runtime acceptance.</p>
<p lang="fa" dir="rtl">این نقشه فقط عضویت ابزارها در دستهٔ عمومی را نشان می‌دهد؛ اتصال فنی، سازگاری یا اجرای آزموده‌شده را اثبات نمی‌کند.</p>
{overview}
<form id="map-controls" class="filters" role="search" aria-label="Filter map" hidden>
<div class="field"><label for="map-query">Find a category or tool</label><input id="map-query" name="q" type="search" autocomplete="off" placeholder="RAG, Whisper, MCP"></div>
<div class="field"><label for="map-category">Category</label><select id="map-category" name="category"><option value="">All categories</option>{"".join(options)}</select></div>
<button class="button reset" type="reset">Reset map</button></form>
<p id="map-status" class="help" role="status">{len(items)} tools in {len(groups)} categories.</p>
<p class="help" id="map-empty" hidden>No tools match these filters. Try another query or reset.</p>
<noscript><p>The map remains browsable via the category disclosure lists. Search and combined filtering require JavaScript.</p></noscript>
<div id="map-groups" class="grid">{"".join(nodes)}</div></section>"""


def build():
    items=read('public_examples.json')['items']
    api=read('free_ai_model_api.json')
    categories=Counter(v['category'] for v in items)
    if len({v['id'].lower() for v in items})!=len(items):
        raise ValueError('Duplicate public catalogue IDs')
    if any(v.get('approved_for_execution') is not False for key in ('providers','models','routes') for v in api[key]):
        raise ValueError('Public API references cannot signal execution approval')
    esc=html.escape
    def filt(name):return '../tools/?'+esc(urlencode({'category':name}),quote=True)+'#catalogue'
    titles={'Trading Research & Backtesting':'پژوهش ترید و بک‌تست','Learning & Education':'آموزش تعاملی','SEO & AI Visibility':'سئو و دیده‌شدن در AI','MCP, Skills & Plugins':'اسکیل‌ها و MCP','AI Coding':'کدنویسی با AI','RAG & Search':'بازیابی دانش و جست‌وجو'}
    cards=[]
    for n,c in sorted(categories.items(),key=lambda x:x[0].casefold()):
        desc=titles.get(n)
        cards.append(f'<article class="card" data-category="{esc(n,quote=True)}"><h3><a href="{filt(n)}">{esc(n)}</a></h3>'
                     +(f'<p lang="fa" dir="rtl">{esc(desc)}</p>' if desc else '')
                     +f'<p><strong>{c}</strong> source-linked {"tool" if c==1 else "tools"}</p></article>')
    home=(ROOT/'index.html').read_text(encoding='utf-8')
    start=home.index('<svg',home.index('class="brand"')); end=home.index('</svg>',start)+6
    logo=home[start:end]
    source_file=ROOT/'data/official_service_references.json'
    services=json.loads(source_file.read_text(encoding="utf-8"))["items"] if source_file.exists() else []
    service_links="".join(f'<li><a href="{esc(x["url"],quote=True)}" rel="noopener noreferrer">{esc(x["name"])}</a></li>' for x in services)
    service_section=f'<section class="notice"><h2>Official service references | مستندات رسمی سرویس‌ها</h2><p>Documentation links only; not GitHub repository profiles. Account access, pricing, licenses and runtime have not been independently approved. | صرفاً لینک رسمی؛ بدون تأیید اتصال حساب یا اجرای سرویس.</p><ul class="checklist">{service_links}</ul></section>' if services else ""
    official_file=ROOT/'data/official_registry_references.json'
    official=json.loads(official_file.read_text(encoding="utf-8"))["items"] if official_file.exists() else []
    registry_links=[]
    from urllib.parse import urlparse
    for item in official:
        url=item.get("pinned_source_url") or item.get("version_url")
        parsed=urlparse(url or "")
        if parsed.scheme!="https" or parsed.netloc not in {"huggingface.co","www.npmjs.com","pypi.org"}:
            raise ValueError("Unexpected official registry reference URL")
        if item.get("runtime")!="NOT_RUN":
            raise ValueError("Registry source reference cannot imply runtime acceptance")
        ref=item.get("revision") or item.get("version")
        kind="Model card / exact revision" if item["kind"]=="model" else "Package / publisher-declared version"
        registry_links.append(f'<li data-registry-id="{esc(item["id"],quote=True)}"><a href="{esc(url,quote=True)}" rel="noopener noreferrer">{esc(item["name"])}</a> · {esc(kind)} · <code>{esc(ref)}</code> · declared terms: {esc(item["registry_license"])} · runtime NOT_RUN</li>')
    registry_section=f'<section class="notice" id="official-registry-references"><h2>Official model and package registry references | منابع رجیستری مدل و بسته</h2><p>{len(official)} separate registry records, not additional GitHub tool profiles. Model cards and exact revisions, or publisher-declared package versions only. No weights or packages downloaded, no API access/free entitlement or runtime/security acceptance. Package release digests are published metadata, not independently recomputed.</p><p lang="fa" dir="rtl">این منابع جدا از شمار ابزارهای گیت‌هاب‌اند؛ صرفاً کارت مدل، نسخه یا دادهٔ رسمی رجیستری، بدون تأیید اجرا یا دسترسی رایگان.</p><ul class="checklist">{"".join(registry_links)}</ul></section>' if official else ""
    out=f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Atlas ecosystem | Ashegh AI Tool Atlas</title><meta name="description" content="Explore public tool categories, documented model and API references, and source-linked catalogue relationships."><link rel="canonical" href="https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/ecosystem/"><link rel="stylesheet" href="../assets/atlas.css"><link rel="stylesheet" href="../assets/atlas-motion.css"><script src="../assets/atlas-motion.js" defer></script><link rel="stylesheet" href="../assets/atlas-classic.css"><script defer src="../assets/atlas-classic.js"></script></head>
<body><a class="skip" href="#content">Skip to ecosystem</a><header class="dark top"><nav class="wrap nav" aria-label="Site navigation">
<a href="../index.html" class="brand">{logo}Ashegh AI Tool Atlas</a><div class="navlinks"><a href="../tools/">Catalogue</a><a href="../compare/">Compare</a><a href="../project-bootstrap/">Project Bootstrap</a><a href="./" aria-current="page">Ecosystem</a></div>
</nav></header>
<header class="hero dark"><div class="wrap subhero"><p class="eyebrow">Catalogue map <span lang="fa" dir="rtl">| نقشهٔ اطلس</span></p><h1>Atlas ecosystem</h1>
<p class="lede">One public map for tools, model/API references, research categories and project skill guides.</p></div></header>
<main id="content" class="wrap main document-body" tabindex="-1">
<details class="atlas-classic-disclosure"><summary data-classic-en="All Atlas sections" data-classic-fa="همه بخش‌های اطلس">All Atlas sections</summary><section class="notice" aria-labelledby="public-surfaces"><h2 id="public-surfaces">Public sections <span lang="fa" dir="rtl">| بخش‌های عمومی</span></h2>
<ul class="checklist"><li><a href="../tools/">Tool catalogue</a>: <strong id="public-count">{len(items)}</strong> source-linked tools in <strong id="category-count">{len(categories)}</strong> categories.</li>
<li><a href="../project-bootstrap/">Project Bootstrap &amp; Native Skills</a>: bilingual educational guide, not an installed skill bundle.</li>
<li><a href="../free-ai-api/">Free AI Model &amp; API Atlas</a>: <strong>{len(api['providers'])}</strong> providers, <strong>{len(api['models'])}</strong> documented provider-specific model IDs and <strong>{len(api['routes'])}</strong> dynamic router. Runtime and free access are not verified.</li>
<li><a href="freshness/">Source freshness and public evidence</a>: metadata dates, explicit missing snapshots and reviewed contribution entry.</li>
<li><a href="ai-build-guide/">AI build and token guide</a>: starter projects, role-based rollout and reviewed token claims.</li>
<li><a href="topics/">AI engineering topic guides | راهنمای موضوعی</a>: source-linked starting points for six research tasks.</li>
<li><a href="graph/">Knowledge Graph | گراف دانش</a>: documented tool, model, dependency, skill and MCP relationships.</li>
<li><a href="../compare/">Comparison guides</a>: model serving, retrieval, agent frameworks and MCP.</li></ul></section></details>
<section class="notice"><h2>How to read the listings</h2><p>Source review, local installation, native skill discovery and task acceptance are separate. Historical trading research lists charting and backtesting references only. The site does not publish private registry rows, unpublished research, or live trading instructions.</p>
<p lang="fa" dir="rtl">ثبت منبع به معنی نصب، اجرای اسکیل یا تأیید امنیت نیست. بخش ترید فقط برای چارت تاریخی و بک‌تست است.</p></section>
<section class="notice" id="youtube-agent-skill-reference"><h2>YouTube Agent Skill | مرجع اسکیل یوتیوب</h2><p><a href="https://github.com/Jakeschincariol/youtube-agent-skill/blob/a2feb2104981a375ffd4f87ee04f4f5344ac43c6/README.md" rel="noopener noreferrer">Official pinned workflow documentation</a> describes eleven draft-only creator skills, including hook, packaging, retention and editing workflows. <a href="https://github.com/Jakeschincariol/youtube-agent-skill/blob/a2feb2104981a375ffd4f87ee04f4f5344ac43c6/LICENSE" rel="noopener noreferrer">Root MIT license</a>. <strong>HOLD / runtime NOT_RUN</strong>: documentary reference, not a promoted catalogue tool, installation or publishing approval. <a href="https://github.com/MohammadRezaHalakoo/ashegh-ai-tool-atlas-/blob/main/data/manual_skill_candidates.json" rel="noopener noreferrer">Existing review queue</a> retains account, content-rights and publication gates.</p><p lang="fa" dir="rtl">صرفاً مرجع مستندات و لینک منبع؛ در صف بازبینی باقی می‌ماند و تأیید نصب، اجرا یا انتشار خودکار نیست.</p></section>
<details class="atlas-classic-disclosure"><summary data-classic-en="Browse all categories" data-classic-fa="مرور همه دسته‌ها">Browse all categories</summary><section aria-labelledby="all-categories"><div class="headrow"><h2 id="all-categories">All catalogue categories <span lang="fa" dir="rtl">| همهٔ دسته‌ها</span></h2></div><div class="grid">{''.join(cards)}</div></section></details>
{relationship_map(items)}
{service_section}{registry_section}</main><footer class="wrap foot"><a href="../index.html">Back to Atlas</a> · Sources only, not endorsements.</footer><script src="../assets/ecosystem-map.js" defer></script></body></html>
"""
    dest=ROOT/'ecosystem'/'index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(out,encoding='utf-8')
    return len(items),len(categories)

if __name__=='__main__':
    print('Generated ecosystem index:',build())
