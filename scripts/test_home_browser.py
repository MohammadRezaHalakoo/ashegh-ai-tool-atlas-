"""Optional reproducible Chromium smoke, never deploys. Requires Playwright and Chromium."""
import argparse
import json
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
import sys
import threading
from urllib.parse import parse_qs, urlparse
from playwright.sync_api import sync_playwright, expect

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--screenshots', type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    total=len(json.loads((root/'data/public_examples.json').read_text())['items'])
    subprocess.run([sys.executable, str(root/'scripts/build_tool_pages.py')], check=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root.parent)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/{root.name}/'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'), args=['--no-sandbox'])
            for width in (320,390,768,1440):
                page=browser.new_page(viewport={'width':width,'height':1000 if width>540 else 920},device_scale_factor=1)
                errors=[]
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(url)
                count=page.locator('#count')
                expect(count).to_contain_text(f'{total} tools shown')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                assert page.locator('#cards article').count()==total
                if args.screenshots and width in (390,1440):
                    args.screenshots.mkdir(parents=True,exist_ok=True)
                    page.screenshot(path=str(args.screenshots/('Atlas-mobile.png' if width==390 else 'Atlas-desktop.png')))
                q=page.get_by_role('searchbox', name='Search tools')
                q.fill('n8n')
                expect(count).to_contain_text('1 tool shown')
                expect(page.get_by_role('heading',name='n8n',exact=True)).to_be_visible()
                q.fill('recognition whisper')
                assert 1 <= page.locator('#cards article').count() <= 2
                q.fill('not-an-atlas-tool-987')
                expect(page.get_by_text('No matching tools.',exact=True)).to_be_visible()
                page.get_by_role('button',name='Show all tools').click()
                expect(q).to_be_focused()
                expect(count).to_contain_text(f'{total} tools shown')
                chip=page.get_by_role('button',name='Build agents')
                chip.focus()
                page.keyboard.press('Enter')
                expect(chip).to_have_attribute('aria-pressed','true')
                expect(count).to_contain_text('5 tools shown')
                assert parse_qs(urlparse(page.url).query)['category']==['Agent Frameworks']
                page.reload()
                expect(count).to_contain_text('5 tools shown')
                q.fill('lang')
                expect(count).to_contain_text('2 tools shown')
                page.locator('#sort').select_option('category')
                q.fill('');page.locator('#category').select_option('')
                cats=page.locator('.card .pill').all_text_contents()
                assert cats==sorted(cats)
                if width==1440:
                    for href in page.locator('#cards h3 a').evaluate_all('(links)=>links.map(a=>a.href)'):
                        res=page.request.get(href);assert res.ok,href
                    for a in page.locator('.card-foot a[target=_blank]').all():
                        assert 'noopener' in a.get_attribute('rel')
                        assert (a.get_attribute('href') or '').startswith('https://github.com/')
                    assert page.request.get(url+'compare/index.html').ok
                    assert page.request.get(url+'tools/index.html').ok
                assert not errors,errors
                page.close()
                print(f'PASS {width}px responsive, search, reset, keyboard, filters, URL restoration, sort')
            page=browser.new_page()
            page.route('**/source_metadata.json',lambda route:route.fulfill(status=503,body='Unavailable'))
            page.goto(url)
            expect(page.locator('#count')).to_contain_text(f'{total} tools shown')
            page.close()
            page=browser.new_page()
            page.route('**/public_examples.json',lambda route:route.fulfill(status=503,body='Unavailable'),times=1)
            page.goto(url)
            expect(page.get_by_role('alert')).to_contain_text('couldn’t load')
            page.get_by_role('button',name='Try again').click()
            expect(page.locator('#count')).to_contain_text(f'{total} tools shown')
            print(f'PASS {total} local profile routes, source links, navigation, optional metadata failure, catalogue failure + retry')
    finally:
        server.shutdown()
if __name__=='__main__':
    main()
