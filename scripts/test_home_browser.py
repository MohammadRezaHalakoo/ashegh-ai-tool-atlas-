"""Optional reproducible Chromium smoke, never deploys. Requires Playwright and Chromium."""
import argparse
import functools
import json
import re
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
    items=json.loads((root/'data/public_examples.json').read_text())['items']
    size=len(items)
    def matches(query,category=None):
        def norm(text):
            return re.sub(r'[^\w]+',' ',text.lower().replace('_',' ')).strip()
        found=sum((category is None or x['category']==category)
                  and all(t in norm(' '.join(x[k] for k in ('name','description','category','id')))
                          for t in norm(query).split()) for x in items)
        return f'{found} matching {"tool" if found==1 else "tools"}'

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
                page.goto(url+"#catalogue")
                count=page.locator('#count')
                expect(count).to_contain_text(matches(''))
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                assert page.locator('#cards article').count()==min(24,size)
                page.locator('#atlas-lang').focus(); page.keyboard.press('Enter')
                expect(page.locator('html')).to_have_attribute('lang','fa'); expect(page.locator('html')).to_have_attribute('dir','rtl')
                expect(count).to_contain_text(f'{size} ابزار منطبق')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                page.locator('#atlas-lang').click();expect(page.locator('html')).to_have_attribute('lang','en');expect(page.locator('html')).to_have_attribute('dir','ltr')
                if args.screenshots and width in (390,1440):
                    args.screenshots.mkdir(parents=True,exist_ok=True)
                    page.screenshot(path=str(args.screenshots/('Atlas-mobile.png' if width==390 else 'Atlas-desktop.png')))
                q=page.get_by_role('searchbox', name='Search tools')
                q.fill('n8n')
                expect(count).to_contain_text(matches('n8n'))
                expect(page.get_by_role('heading',name='n8n',exact=True)).to_be_visible()
                q.fill('recognition whisper')
                expect(count).to_contain_text(matches('recognition whisper'));expect(page.get_by_role('heading',name='whisper',exact=True)).to_be_visible()
                q.fill('not-an-atlas-tool-987')
                expect(page.get_by_text('No matching tools.',exact=True)).to_be_visible()
                page.get_by_role('button',name='Show all tools').click()
                expect(q).to_be_focused()
                expect(count).to_contain_text(matches(''))
                chip=page.get_by_role('button',name='Build agents')
                chip.focus()
                page.keyboard.press('Enter')
                expect(chip).to_have_attribute('aria-pressed','true')
                expect(count).to_contain_text(matches('', 'Agent Frameworks'))
                assert parse_qs(urlparse(page.url).query)['category']==['Agent Frameworks']
                page.reload()
                expect(count).to_contain_text(matches('', 'Agent Frameworks'))
                q.fill('lang')
                expect(count).to_contain_text(matches('lang','Agent Frameworks'))
                page.locator('#sort').select_option('category')
                q.fill('');page.locator('#category').select_option('')
                cats=page.locator('.card .pill').all_text_contents()
                assert cats==page.evaluate("(names)=>names.slice().sort((a,b)=>a.localeCompare(b))",cats),cats
                if width==1440:
                    links=[]
                    while True:
                        page_links=page.locator('#cards h3 a').evaluate_all('(links)=>links.map(a=>a.href)')
                        assert len(page_links)<=24
                        links.extend(page_links)
                        next_page=page.locator('#atlas-next')
                        if not next_page.is_visible() or not next_page.is_enabled():break
                        next_page.click()
                    assert len(links)==len(set(links))==size
                    for href in links:
                        res=page.request.get(href);assert res.ok,href
                    for a in page.locator('.card-foot a[target=_blank]').all():
                        assert 'noopener' in a.get_attribute('rel')
                        assert (a.get_attribute('href') or '').startswith('https://github.com/')
                    assert page.request.get(url+'compare/index.html').ok
                    assert page.request.get(url+'tools/index.html').ok
                domains=page.locator('#browse-domains').locator('..')
                domains.get_by_role('link', name=re.compile('Trading research')).click()
                expect(page.locator('#category')).to_have_value('Trading Research & Backtesting')
                expect(page.locator('#count')).to_contain_text(matches('', 'Trading Research & Backtesting'))
                expect(page.get_by_role('heading',name='Backtrader',exact=True)).to_be_visible()
                target=page.get_by_role('heading',name='mplfinance',exact=True)
                trading_count=sum(x['category']=='Trading Research & Backtesting' for x in items)
                assert trading_count>0
                for _ in range((trading_count+23)//24):
                    if target.is_visible():break
                    next_page=page.locator('#atlas-next')
                    if not next_page.is_enabled():break
                    next_page.click()
                expect(target).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                assert not errors,errors
                page.close()
                print(f'PASS {width}px responsive, search, reset, keyboard, filters, URL restoration, sort')
            page=browser.new_page()
            page.route('**/source_metadata.json',lambda route:route.fulfill(status=503,body='Unavailable'))
            page.goto(url+"#catalogue")
            expect(page.locator('#count')).to_contain_text(matches(''))
            page.close()
            page=browser.new_page()
            page.route('**/public_examples.json',lambda route:route.fulfill(status=503,body='Unavailable'),times=1)
            page.goto(url+"#catalogue")
            expect(page.get_by_role('alert')).to_contain_text('couldn’t load')
            page.get_by_role('button',name='Try again').click()
            expect(page.locator('#count')).to_contain_text(matches(''))
            print(f'PASS {size} local profile routes, source links, navigation, optional metadata failure, catalogue failure + retry')
    finally:
        server.shutdown()
if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        import traceback
        detail=' | '.join(traceback.format_exc().splitlines()[-15:]).replace('%','%25').replace('\n','%0A').replace('\r','%0D')
        print('::error::Browser smoke failure: '+detail,flush=True)
        raise
