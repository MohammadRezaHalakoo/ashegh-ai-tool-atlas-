"""Generate the standalone project bootstrap page from reviewed local inputs."""
import hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT / "bootstrap"
def build():
    config=json.loads((ASSETS/"config.json").read_text(encoding="utf-8"))
    assert config["private"] is False
    target=ROOT/"project-bootstrap/index.html"
    home="../index.html"
    homepage=(ROOT/"index.html").read_text(encoding="utf-8")
    nav=re.search(r'<header class="dark top">.*?</header>',homepage,re.S).group()
    nav=re.sub(r'href="([^"]+)"',lambda m:'href="../'+m[1].removeprefix('./')+'"',nav)
    for label,ident in [('Catalogue','catalogue'),('Compare','compare'),('Profiles','profiles'),('Project Bootstrap','bootstrap')]:
        nav=nav.replace('>'+label+'</a>', ' id="nav-'+ident+'"'+(' aria-current="page"' if ident=='bootstrap' else '')+'>'+label+'</a>')
    nav=nav.replace('</nav>','<button class="button ghost bootstrap-language" type="button" id="language" aria-label="فارسی — Change language">فارسی</button></nav>')
    version=hashlib.sha256((ROOT/'assets/atlas.css').read_bytes()).hexdigest()[:12]
    style=f'<link rel="stylesheet" href="../assets/atlas.css?v={version}">'
    payload=json.dumps(config,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    page=(ASSETS/"template.html").read_text(encoding="utf-8").replace("__HOME__",home).replace("__NAV__",nav).replace("__STYLE__",style).replace("__DATA__",payload).replace("__SCRIPT__",(ASSETS/"ui.js").read_text(encoding="utf-8"))
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(page,encoding="utf-8")
    return target
if __name__=="__main__": print(build())

