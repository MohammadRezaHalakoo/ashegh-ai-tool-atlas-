"""Actual responsive catalogue before/after gate; baseline source is pinned by CI."""
import argparse
import functools
import json
import os
import threading
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_):pass

@contextmanager
def serve(root):
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:yield f'http://127.0.0.1:{server.server_port}/'
    finally:server.shutdown()

def geometry(page):
    return page.evaluate("""() => {
      const rect = s => { const r=document.querySelector(s).getBoundingClientRect();return {top:Math.round(r.top),bottom:Math.round(r.bottom),height:Math.round(r.height)}; };
      return {search:rect('#filters input[name=q]'),filters:rect('#filters'),summary:rect('#count'),
        cards:rect('#cards'),viewport:{width:innerWidth,height:innerHeight},
        overflow:document.documentElement.scrollWidth>innerWidth};
    }""")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',required=True,type=Path)
    parser.add_argument('--output',type=Path,default=Path('ui-priority-artifacts'))
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    rows=json.loads((ROOT/'data/public_examples.json').read_text())['items']
    expected=sum('whisper' in ' '.join(x[k] for k in ('id','category','description','name')).lower() for x in rows)
    # Exact baseline layout is served with the same public manifest, to isolate layout changes.
    assert args.baseline.joinpath('index.html').is_file()
    receipts=[];errors=[]
    with serve(args.baseline) as before_url,serve(ROOT) as after_url,sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
        for width in (320,390,1363):
            for lang in ('en','fa'):
                for label,route in [('home-catalogue','?lang='+lang+'#catalogue'),('directory','tools/index.html?lang='+lang)]:
                    name=f'{label}-{width}-{lang}'; viewport={'width':width,'height':844 if width<540 else 900}
                    figures={}
                    for stage,base in [('before',before_url),('after',after_url)]:
                        page=browser.new_page(viewport=viewport,device_scale_factor=1)
                        page.on('pageerror',lambda e: errors.append(str(e)))
                        page.goto(base+route,wait_until='networkidle')
                        expect(page.locator('#cards article')).to_have_count(min(24,len(rows)))
                        expect(page.locator('html')).to_have_attribute('lang',lang)
                        expect(page.locator('html')).to_have_attribute('dir','rtl' if lang=='fa' else 'ltr')
                        figures[stage]=geometry(page)
                        page.screenshot(path=str(args.output/f'{stage}-{name}.png'))
                        if stage=='after':
                            box=page.locator('#filters input[name=q]')
                            assert figures[stage]['search']['top']>=0 and figures[stage]['search']['bottom']<=viewport['height'],figures[stage]
                            assert figures[stage]['summary']['bottom']<=viewport['height'],figures[stage]
                            assert not figures[stage]['overflow'],figures[stage]
                            assert page.locator('#listing-panel').evaluate("""s => s.querySelector('#filters').compareDocumentPosition(s.querySelector('#catalogue-resources')) & Node.DOCUMENT_POSITION_FOLLOWING""")
                            assert page.locator('#listing-panel').evaluate("""s => s.querySelector('#count').compareDocumentPosition(s.querySelector('#topics')) & Node.DOCUMENT_POSITION_FOLLOWING""")
                            page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
                            axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                            assert not axe['violations'],[(v['id'],[n['target'] for n in v['nodes']][:5]) for v in axe['violations']]
                            box.focus();expect(box).to_be_focused();box.fill('whisper')
                            expect(page.locator('#count')).to_contain_text(f'{expected} '+('matching tools' if lang=='en' else 'ابزار منطبق'))
                            expect(page.locator('#cards article')).to_have_count(expected)
                            expected_compare='lang=fa' if lang=='fa' else 'compare/index.html'
                            assert expected_compare in page.locator('#cards [data-focus-action=compare]').first.get_attribute('href')
                            box.fill('not-an-atlas-tool-987')
                            expect(page.locator('#cards article')).to_have_count(0)
                            page.locator('#reset-empty').click();expect(box).to_be_focused()
                            page.locator('#catalogue-resources-jump').focus();page.keyboard.press('Enter')
                            expect(page.locator('#catalogue-resources-title')).to_be_focused()
                            assert page.locator('.catalogue-toolbar a').count()==3
                            assert page.locator('.domain-group').count()==3
                            assert page.locator('.domain-chip').count()==11
                            page.locator('.domain-chip[data-domain-label="Speech & Audio"]').click()
                            expect(page.locator('#category')).to_have_value('Speech & Audio')
                            expect(page.locator('html')).to_have_attribute('lang',lang)
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                        page.close()
                    # Material measured improvement, not a heuristic design score.
                    assert figures['after']['search']['top']+120<figures['before']['search']['top'],(name,figures)
                    receipts.append({'case':name,'measurements':figures,'search_top_improvement_px':figures['before']['search']['top']-figures['after']['search']['top'],'whisper_matches':expected,'axe_violations_after':0,'keyboard_and_navigation':'PASS'})
        browser.close()
    assert not errors,errors
    result={'scope':'Chromium scoped lab; not WCAG certification','baseline_sha':'f6a5455b33acfbadd173c2714e3362d05ccff07a','catalogue_count':len(rows),'observations':receipts}
    (args.output/'catalogue-priority-receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
