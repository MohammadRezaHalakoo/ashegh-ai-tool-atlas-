"""Actual public package: finite motion, data parity, no fake runtime status."""
import argparse, json, os
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--candidate',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    args=parser.parse_args()
    items=json.loads((args.candidate/'data/public_examples.json').read_text())['items']
    counts=Counter(x['category'] for x in items)
    top=sorted(counts.items(),key=lambda x:(-x[1],x[0].casefold()))[:6]
    assert len({x['id'].lower() for x in items})==len(items)
    server,url=serve(args.candidate); rows=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in (320,360,390,768,1280):
                for preference in ('reduce','no-preference'):
                    page=browser.new_page(viewport={'width':width,'height':900},reduced_motion=preference)
                    errors=[];external=[]
                    page.on('pageerror',lambda e: errors.append(str(e)))
                    page.on('request',lambda r:external.append(r.url) if not r.url.startswith(url) and not r.url.startswith('data:') else None)
                    def no_overflow():assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(width,preference,page.url)
                    page.goto(url+'?lang=en&view=legacy')
                    progress=page.locator('#atlas-motion-progress')
                    visual=page.locator('#atlas-catalogue-progress .atlas-measure')
                    expect(visual).to_be_visible()
                    visual.scroll_into_view_if_needed()
                    if preference=='no-preference':expect(visual).to_have_attribute('data-motion-visible','true')
                    else:assert visual.get_attribute('data-motion-visible') is None
                    fill=visual.locator('.atlas-measure-fill')
                    assert abs(float(fill.get_attribute('width'))-min(len(items)/5100,1)*1000)<.00001
                    assert fill.evaluate('(e)=>getComputedStyle(e).animationName')==('none' if preference=='reduce' else 'atlas-measure-reveal')
                    assert int(progress.get_attribute('value'))==min(len(items),5100)
                    assert progress.get_attribute('max')=='5100'
                    assert page.locator('#atlas-motion-count').inner_text().replace(',','')==str(len(items))
                    assert page.locator('#atlas-progress-note').inner_text().count('not a forecast')==1
                    assert '5,100' in page.locator('#atlas-progress-note').inner_text()
                    assert f'{max(5100-len(items),0):,}' in page.locator('#atlas-progress-note').inner_text()
                    assert not page.locator('#cards article').count()
                    no_overflow()
                    page.locator('#atlas-lang').focus();page.keyboard.press('Enter')
                    expect(page.locator('html')).to_have_attribute('dir','rtl')
                    assert 'پیش‌بینی' in page.locator('#atlas-progress-note').inner_text()
                    assert '5100' in page.locator('#atlas-progress-note').inner_text()
                    assert str(max(5100-len(items),0)) in page.locator('#atlas-progress-note').inner_text()
                    no_overflow()
                    page.goto(url+'tools/index.html')
                    expect(page.locator('#cards article')).to_have_count(24)
                    assert page.locator('#atlas-catalogue-progress').count()==0
                    assert page.locator('#cards article').first.evaluate('(e)=>getComputedStyle(e).animationName')=='none'
                    page.goto(url+'ecosystem/index.html')
                    values=page.locator('.atlas-taxonomy-bars li').evaluate_all('(xs)=>xs.map(x=>[new URL(x.querySelector("a").href).searchParams.get("category"),+x.querySelector("progress").value,+x.querySelector("progress").max])')
                    assert all(page.locator('.atlas-taxonomy-bars a').all_text_contents()),'Labels must remain visible'
                    assert values==[[name,count,len(items)] for name,count in top],values
                    chart=page.locator('.atlas-taxonomy-bars .atlas-measure').first;chart.scroll_into_view_if_needed()
                    if preference=='no-preference':expect(chart).to_have_attribute('data-motion-visible','true')
                    else:assert chart.get_attribute('data-motion-visible') is None
                    assert abs(float(chart.locator('.atlas-measure-fill').get_attribute('width'))-top[0][1]/len(items)*1000)<.00001
                    assert chart.locator('.atlas-measure-fill').evaluate('(e)=>getComputedStyle(e).animationName')==('none' if preference=='reduce' else 'atlas-measure-reveal')
                    no_overflow()
                    link=page.locator('.atlas-taxonomy-bars a').first;link.focus();page.keyboard.press('Enter')
                    expect(page.locator('#map-category')).to_have_value(top[0][0])
                    page.goto(url+'ecosystem/graph/index.html')
                    expect(page.locator('html')).to_have_attribute('data-atlas-react-graph','ready')
                    node=page.locator('#graph-node');val=node.locator('option').nth(1).get_attribute('value')
                    node.select_option(val);expect(page.locator('#graph-network')).to_have_attribute('data-atlas-focus','true')
                    expect(page.locator('#graph-ledger article').first).to_be_visible()
                    edge=page.locator('#graph-network .net-line').first
                    anim=edge.evaluate('(e)=>getComputedStyle(e).animationName')
                    assert anim==('none' if preference=='reduce' else 'atlas-edge-reveal'),anim
                    no_overflow()
                    page.goto(url+'project-bootstrap/index.html?lang=en')
                    page.locator('#wizard-all').click()
                    stage=page.locator('#atlas-stage-list li')
                    expect(stage).to_have_count(4)
                    assert stage.evaluate_all('(xs)=>xs.map(x=>x.dataset.stageState)')==['REFERENCE_SELECTED','NOT_RUN','NOT_RUN','HOLD']
                    status=page.locator('#atlas-stage-detail').inner_text()
                    assert page.locator('#blueprint-select').input_value() in status and 'review required' in status
                    page.locator('#blueprint-tier').select_option('production')
                    expect(page.locator('#atlas-stage-detail')).to_contain_text('PRODUCTION')
                    page.locator('#language').focus();page.keyboard.press('Enter')
                    expect(page.locator('html')).to_have_attribute('dir','rtl')
                    expect(page.locator('#atlas-stage-build')).to_have_text('ساخت')
                    assert stage.evaluate_all('(xs)=>xs.map(x=>x.dataset.stageState)')==['REFERENCE_SELECTED','NOT_RUN','NOT_RUN','HOLD']
                    assert stage.first.evaluate('(e)=>getComputedStyle(e).animationName')==('none' if preference=='reduce' else 'atlas-stage-focus')
                    no_overflow()
                    assert not errors,errors
                    assert not external,external
                    rows.append({'width':width,'motion':preference,'data':len(items),'categories':len(counts),'top_six':values,'graph_animation':anim,'stage_statuses':['REFERENCE_SELECTED','NOT_RUN','NOT_RUN','HOLD'],'errors':errors,'external':external})
                    print('PASS',width,preference,flush=True)
                    page.close()
            browser.close()
        args.receipt.write_text(json.dumps({'classification':'ACTUAL_BROWSER_LOCAL_PUBLIC_PACKAGE','cases':rows},indent=2,ensure_ascii=False))
        assert len(rows)==10
    finally:server.shutdown()

if __name__=='__main__':main()
