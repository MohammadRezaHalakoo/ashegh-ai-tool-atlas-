"""Real Chromium lab checks on owned Atlas only; automated axe is not WCAG certification."""
import functools, json, os, subprocess, sys, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main():
    axe=Path(os.environ['ATLAS_AXE_PATH'])
    if not axe.is_file():raise RuntimeError("Pinned axe-core file unavailable")
    subprocess.run([sys.executable,str(ROOT/"scripts/build_tool_pages.py")],check=True)
    items=json.loads((ROOT/"data/public_examples.json").read_text())["items"]
    profile=items[0]["id"][7:].replace("/","--").lower()
    server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT.parent)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}/{ROOT.name}/"
    routes=["","compare/","ecosystem/","ecosystem/freshness/","project-bootstrap/","free-ai-api/",f"tools/{profile}.html"]
    failures=[]; observations=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv("ATLAS_CHROMIUM"),args=["--no-sandbox"])
            for width in (320,390,768,1440):
                for route in routes:
                    page=browser.new_page(viewport={"width":width,"height":920},device_scale_factor=1)
                    errors=[]
                    page.on("pageerror",lambda e:errors.append(str(e)))
                    page.goto(base+route,wait_until="networkidle")
                    if route=="":
                        expect(page.locator("#count")).to_contain_text(str(len(items))+" in the public catalogue")
                    if route=="free-ai-api/":
                        expect(page.locator("#count")).to_contain_text("matching references")
                    excess=page.evaluate("document.documentElement.scrollWidth > innerWidth")
                    if excess:failures.append({"route":route,"width":width,"issue":"horizontal document overflow"})
                    page.add_script_tag(path=str(axe))
                    result=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                    for v in result["violations"]:
                        failures.append({"route":route,"width":width,"issue":v["id"],"impact":v["impact"],"targets":[n["target"] for n in v["nodes"]][:8]})
                    if errors:failures.append({"route":route,"width":width,"issue":"page.error","details":errors[:4]})
                    nav=page.evaluate("()=>{const n=performance.getEntriesByType('navigation')[0];return n?{domContentLoadedMs:n.domContentLoadedEventEnd,loadMs:n.loadEventEnd}:null}")
                    observations.append({"route":route,"width":width,"locale":"en","axe_violations":len(result["violations"]),"document_overflow":excess,"local_lab_navigation":nav})
                    print(f"AXE {width} {route or '/'}: {len(result['violations'])} violations; overflow {excess}")
                    page.close()
                page=browser.new_page(viewport={"width":width,"height":920})
                page.goto(base+"?lang=fa",wait_until="networkidle")
                expect(page.locator("html")).to_have_attribute("dir","rtl")
                page.add_script_tag(path=str(axe))
                result=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                excess=page.evaluate("document.documentElement.scrollWidth > innerWidth")
                observations.append({"route":"","width":width,"locale":"fa","axe_violations":len(result["violations"]),"document_overflow":excess})
                if excess:failures.append({"route":"","width":width,"locale":"fa","issue":"horizontal document overflow"})
                for v in result["violations"]:failures.append({"route":"","width":width,"locale":"fa","issue":v["id"],"targets":[n["target"] for n in v["nodes"]][:8]})
                page.close()
            page=browser.new_page(viewport={"width":390,"height":920})
            page.goto(base,wait_until="networkidle")
            page.keyboard.press("Tab")
            active=page.evaluate("document.activeElement?.textContent")
            if "Skip" not in (active or "") and "پرش" not in (active or ""):failures.append({"issue":"skip link not first keyboard target","active":active})
            page.keyboard.press("Enter")
            if page.evaluate("document.activeElement?.id")!="catalogue":failures.append({"issue":"skip link did not focus catalogue"})
            page.close()
            browser.close()
    finally:server.shutdown()
    artifact=Path(os.getenv("ATLAS_QA_RECEIPT","browser-lab-receipt.json"));artifact.write_text(json.dumps({"observations":observations,"findings":failures,"scope":"Local Chromium lab only; automated axe is not manual WCAG certification or field Web Vitals."},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if failures:
        for f in failures:print("::error::"+json.dumps(f,ensure_ascii=False))
        raise SystemExit(f"Accessibility/layout smoke failed: {len(failures)} findings")
    print("PASS 32 route/viewport automated axe and overflow checks, keyboard skip smoke. Manual WCAG and field Web Vitals not established.")
if __name__=="__main__":
    try: main()
    except Exception:
        import traceback
        print("::error::Accessibility lab error: "+" | ".join(traceback.format_exc().splitlines()[-12:]).replace("%","%25"),flush=True)
        raise
