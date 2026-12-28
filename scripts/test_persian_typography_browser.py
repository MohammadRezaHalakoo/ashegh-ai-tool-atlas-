"""Actual built public site typography and responsive quality; no field performance claim."""
import argparse, json, os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve

def measure(page):
    return page.evaluate("""async()=>{
      await document.fonts.ready;
      const loaded=await document.fonts.load('650 16px AtlasVazirmatn','سلام ابزارها');
      const metric=s=>{const e=[...document.querySelectorAll(s)].find(node=>node.getClientRects().length);if(!e)return null;const c=getComputedStyle(e),r=e.getBoundingClientRect();return {size:parseFloat(c.fontSize),leading:parseFloat(c.lineHeight),weight:parseInt(c.fontWeight),family:c.fontFamily,top:Math.round(r.top),bottom:Math.round(r.bottom)}};
      return {lang:document.documentElement.lang,dir:document.documentElement.dir,faceLoaded:loaded.length>0&&loaded.every(f=>f.status==='loaded'),body:metric('body'),heading:metric('h1'),section:metric('.headrow h2,.home-intro h2'),label:metric('#filters label,.bootstrap-main .field label'),card:metric('#cards article h3'),description:metric('#cards article p'),metadata:metric('#cards article .meta'),search:metric('#filters input[name=q]'),summary:metric('#count'),mixed:metric('h1 [lang=fa]'),overflow:document.documentElement.scrollWidth>innerWidth};
    }""")
def inspect(browser,base,width,route,mode,screens,tag,axe=None):
    viewport={'width':width,'height':844 if width<540 else 900}
    page=browser.new_page(viewport=viewport,device_scale_factor=1)
    errors=[];resource=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('response',lambda r:resource.append(r.url) if 'Vazirmatn-Variable.woff2' in r.url and r.status==200 else None)
    if mode=='catalogue':
        page.goto(base+route+'?lang=fa');expect(page.locator('#cards article')).to_have_count(24)
        if tag=='candidate':expect(page.locator('html')).to_have_attribute('data-atlas-react-catalogue','ready')
    elif mode=='home':
        page.goto(base+'?lang=fa&view=legacy');expect(page.locator('#home-guide')).to_be_visible()
    elif mode=='bootstrap':
        page.goto(base+route);page.locator('#language').click();expect(page.locator('html')).to_have_attribute('dir','rtl')
    elif mode=='mixed':
        page.goto(base+route);expect(page.locator('#graph-ledger article')).to_have_count(30)
    elif mode=='profile':
        page.goto(base+route);expect(page.locator('h2',has_text='Source evidence | شواهد منبع')).to_be_visible()
    elif mode=='english':
        page.goto(base+'?lang=en&view=legacy');expect(page.locator('#home-guide')).to_be_visible()
    result=measure(page);assert result['faceLoaded'] and resource and not errors
    if mode=='profile':
        result['evidenceHeading']=page.locator('h2',has_text='Source evidence | شواهد منبع').evaluate("""async el=>{const loaded=await document.fonts.load('500 16px AtlasPersianGlyphs','شواهد');return {family:getComputedStyle(el).fontFamily,arabicFaceLoaded:loaded.length>0&&loaded.every(f=>f.status==='loaded'),text:el.textContent}}""")
        if tag=='candidate':assert result['evidenceHeading']['arabicFaceLoaded'] and result['evidenceHeading']['family'].startswith('AtlasPersianGlyphs') and 'Georgia' in result['evidenceHeading']['family'],result

    assert not result['overflow'],(tag,width,mode,result)
    if tag=='candidate':
        if mode in ('home','catalogue','bootstrap'):
            assert result['lang']=='fa' and result['dir']=='rtl'
            assert 'AtlasVazirmatn' in result['heading']['family'] and result['heading']['weight']>=720,result
            assert result['heading']['leading']/result['heading']['size']>=1.30,result
            assert result['body']['leading']/result['body']['size']>=1.7,result
        if mode=='catalogue':
            assert result['card']['weight']>=650 and result['card']['leading']/result['card']['size']>=1.38,result
            assert result['description']['size']>=15 and result['description']['leading']/result['description']['size']>=1.7,result
            assert result['metadata']['size']>=13.5 and result['metadata']['leading']/result['metadata']['size']>=1.6,result
            assert result['label']['size']>=14 and result['search']['bottom']<=viewport['height'] and result['summary']['bottom']<=viewport['height'],result
            page.locator('#search').focus();expect(page.locator('#search')).to_be_focused()
        if mode=='mixed':
            assert result['mixed'] and 'AtlasVazirmatn' in result['mixed']['family'] and result['mixed']['weight']>=650,result
        if mode=='english':
            assert 'Georgia' in result['heading']['family'] and result['heading']['weight']==500,result
    if screens and width in (390,1280) and mode in ('home','catalogue'):
        screens.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=str(screens/f'{tag}-{mode}-{width}.png'))
    if axe and tag=='candidate' and mode in ('catalogue','home','mixed','bootstrap'):
        page.add_script_tag(path=str(axe))
        violations=page.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>v.id)")
        assert not violations,(tag,width,mode,violations)
        result['axe']=violations
    page.close();return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--candidate',type=Path,required=True);parser.add_argument('--baseline',type=Path);parser.add_argument('--receipt',type=Path,required=True);parser.add_argument('--screens',type=Path);parser.add_argument('--widths',nargs='+',type=int,default=[320,360,390,768,1280]);a=parser.parse_args()
    sc,uc=serve(a.candidate);sb,ub=serve(a.baseline) if a.baseline else (None,None)
    axe=Path(os.environ['ATLAS_AXE_PATH']) if os.getenv('ATLAS_AXE_PATH') else None
    samples=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in a.widths:
                modes=[('home',''),('catalogue','tools/index.html')]
                if width in (390,1280):modes += [('bootstrap','project-bootstrap/index.html'),('mixed','ecosystem/graph/'),('profile','tools/openai--whisper.html'),('english','')]
                for mode,route in modes:
                    before=inspect(browser,ub,width,route,mode,a.screens,'baseline') if ub else None
                    after=inspect(browser,uc,width,route,mode,a.screens,'candidate',axe)
                    if before and mode=='english':
                        assert before['heading']['family']==after['heading']['family'] and before['heading']['weight']==after['heading']['weight'] and before['heading']['size']==after['heading']['size']
                    samples.append({'width':width,'route':mode,'before':before,'after':after})
                    print('PASS',width,mode,flush=True)
            browser.close()
    finally:
        sc.shutdown()
        if sb:sb.shutdown()
    a.receipt.write_text(json.dumps({'status':'PERSIAN_TYPOGRAPHY_BROWSER_PASS','scope':'actual built static artifact; scoped lab and accessible states, no field certification','samples':samples},indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
