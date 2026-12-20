"""Generate the standalone project bootstrap page from reviewed local inputs."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT / "bootstrap"
def build():
    config=json.loads((ASSETS/"config.json").read_text(encoding="utf-8"))
    assert config["private"] is False
    target=ROOT/"project-bootstrap/index.html"
    home="../index.html"
    payload=json.dumps(config,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    page=(ASSETS/"template.html").read_text(encoding="utf-8").replace("__HOME__",home).replace("__DATA__",payload).replace("__SCRIPT__",(ASSETS/"ui.js").read_text(encoding="utf-8"))
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(page,encoding="utf-8")
    return target
if __name__=="__main__": print(build())
