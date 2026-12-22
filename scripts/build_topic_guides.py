"""Build a navigable task guide using only existing public profile identities."""
import html
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/'
TOPICS=(
 ('agents','Agent engineering & evaluation','مهندسی و ارزیابی ایجنت','Start with a bounded task and compare orchestration, evaluation, and failure recovery before adoption.','وظیفه را محدود کنید؛ کیفیت اجرا و بازیابی خطا را جداگانه بررسی کنید.',('github:openai/codex','github:microsoft/autogen','github:langchain-ai/langgraph'),'../../compare/agent-frameworks.html'),
 ('rag','RAG & knowledge retrieval','بازیابی دانش و RAG','Compare retrieval and indexing choices on the same corpus; measure source grounding and negative cases.','روی مجموعه داده یکسان، بازیابی، استناد و موارد بدون پاسخ را بسنجید.',('github:run-llama/llama_index','github:qdrant/qdrant','github:microsoft/graphrag'),'../../compare/rag-search.html'),
 ('speech','Persian speech & ASR research','پژوهش گفتار فارسی و ASR','Compare speech systems on an independent Persian split; separate WER, latency and hardware.','روی داده فارسی مستقل، خطای واژه، تأخیر و سخت‌افزار را جداگانه بسنجید.',('github:openai/whisper','github:ggml-org/whisper.cpp','github:systran/faster-whisper'),'../../compare/'),
 ('local','Local models & inference','مدل‌ها و اجرای محلی','Check model architecture, memory and runtime compatibility; distinguish documented options from measured throughput.','معماری، حافظه و سازگاری را بررسی کنید؛ سرعت مستند و اندازه‌گیری‌شده یکسان نیستند.',('github:ollama/ollama','github:ggml-org/llama.cpp','github:vllm-project/vllm'),'../../free-ai-api/'),
 ('skills','MCP, skills & project bootstrap','MCP، اسکیل و آماده‌سازی پروژه','Review source revision, permissions and dependencies before selecting a tool; native discovery and invocation require separate evidence.','پیش از انتخاب، نسخه، مجوزها و وابستگی‌ها را بررسی کنید؛ شناسایی و اجرا شواهد جدا دارند.',('github:github/spec-kit','github:anthropics/skills','github:modelcontextprotocol/servers'),'../../project-bootstrap/'),
 ('evaluation','Trustworthy evaluation & observability','ارزیابی و مشاهده‌پذیری','Choose a fixed benchmark, baseline and failure cases; do not promote repository popularity into a quality score.','معیار، خط مبنا و شکست‌ها را ثابت کنید؛ محبوبیت گیت‌هاب معیار کیفیت نیست.',('github:mlflow/mlflow','github:langfuse/langfuse','github:microsoft/playwright'),'../../ecosystem/freshness/'),
)
def build():
    from build_tool_pages import slug
    entries={x['id'].lower():x for x in json.loads((ROOT/'data/public_examples.json').read_text())['items']}
    esc=html.escape; sections=[]
    for key,en,fa,desc,desc_fa,ids,guide in TOPICS:
        refs=[]
        for ident in ids:
            if ident not in entries:raise ValueError('Missing public guide reference: '+ident)
            item=entries[ident]
            refs.append(f'<li><a href="../../tools/{esc(slug(item))}.html">{esc(item["name"])}</a>: {esc(item["description"])}</li>')
        sections.append(f'<article class="card" id="{key}"><h2>{esc(en)} <span lang="fa" dir="rtl">| {esc(fa)}</span></h2><p>{esc(desc)}</p><p lang="fa" dir="rtl">{esc(desc_fa)}</p><ul>{"".join(refs)}</ul><p><a class="doclink" href="{esc(guide)}">Open related Atlas guide →</a></p></article>')
    p=ROOT/'ecosystem/topics/index.html';p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI engineering topic guides | Ashegh AI Tool Atlas</title><meta name="description" content="Source-linked AI engineering task guides for agents, RAG, Persian speech, inference, MCP skills and evaluation, with public tool profiles and review criteria."><link rel="canonical" href="{BASE}ecosystem/topics/"><link rel="stylesheet" href="../../assets/atlas.css"></head><body><a class="skip" href="#content">Skip to guides</a><header class="dark top"><nav class="wrap nav" aria-label="Site navigation"><a class="brand" href="../../">Ashegh AI Tool Atlas</a><div class="navlinks"><a href="../../tools/">Tool profiles</a><a href="../../compare/">Compare</a><a href="../">Ecosystem</a></div></nav></header><header class="hero dark"><div class="wrap subhero"><p class="eyebrow">Task-first research | پژوهش مسئله‌محور</p><h1>AI engineering topic guides</h1><p class="lede" lang="fa" dir="rtl">راهنمای موضوعی مهندسی هوش مصنوعی؛ مسیر انتخاب ابزار و بررسی شواهد.</p></div></header><main id="content" class="wrap main" tabindex="-1"><p class="notice">These are curated starting points, not ranked recommendations, verified integrations, installed tools or benchmark results. Open a profile to inspect the recorded scope and original source.</p><div class="grid">{"".join(sections)}</div><section class="notice"><h2>Help improve the public evidence</h2><p>Propose a correction or new source with an exact revision, applicable license and claim. Submissions require review; no automatic catalogue promotion. Never include private data or credentials.</p><a class="doclink" href="https://github.com/MohammadRezaHalakoo/ashegh-ai-tool-atlas-/issues/new?template=tool-suggestion.yml">Submit public source for review →</a></section></main><footer class="wrap foot"><a href="../freshness/">Source freshness and review policy</a> · <a href="../">Ecosystem</a></footer></body></html>\n''',encoding='utf-8')
    return p
if __name__=='__main__':print(build())
