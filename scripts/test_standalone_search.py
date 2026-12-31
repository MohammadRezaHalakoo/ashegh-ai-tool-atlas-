"""Existing Atlas catalogue is the standalone results route. No new sitemap/profile entries."""
import argparse,json,os
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from playwright.sync_api import sync_playwright,expect
from test_astro_migration_browser import serve
def qs(page):return parse_qs(urlsplit(page.url).query)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);a=ap.parse_args()
 manifest=json.loads((a.candidate/'data/public_examples.json').read_text())['items']
 assert len(manifest)==len({x['id'] for x in manifest})
 count=len(manifest);categories={x['category'] for x in manifest}
 server,base=serve(a.candidate);rows=[];axe=os.getenv('ATLAS_AXE_PATH')
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
   for width in (320,360,390,767,768,769,1280):
    for lang in ('fa','en'):
     p=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
     errors=[];external=[];model=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:(external.append(r.url) if not r.url.startswith(base) else None,model.append(r.url) if ('tinyasr.wasm' in r.url or '.tzf' in r.url) else None))
     p.goto(base+'?lang='+lang);expect(p.locator('#atlas-studio-shell')).to_be_visible()
     expect(p.locator('form[role=search] #intent-query')).to_be_visible()
     root_gutter=p.locator('.main-wrap').evaluate('e=>parseFloat(getComputedStyle(e).paddingInlineStart)')
     hit=p.locator('.studio-search-submit').evaluate('e=>Math.min(e.getBoundingClientRect().width,e.getBoundingClientRect().height)')
     assert root_gutter==(12 if width<=768 else 24) and hit>=44,(width,root_gutter,hit)
     q=p.locator('#intent-query');q.fill('Whisper');expect(p.locator('#atlas-studio-shell .tool-card').first).to_be_visible(timeout=30000)
     if lang=='fa':q.press('Enter')
     else:p.locator('.studio-search-submit').click()
     p.wait_for_url('**/tools/?*')
     assert qs(p).get('q')==['Whisper'] and qs(p).get('lang')==[lang]
     expect(p.locator('#cards .card').first).to_be_visible(timeout=30000)
     assert p.locator('#search').input_value()=='Whisper'
     current_cards=p.locator('#cards .card').count()
     assert current_cards==6,(width,lang,current_cards)
     assert str(count) in p.locator('#count').inner_text()
     assert p.locator('meta#atlas-query-robots').get_attribute('content')=='noindex,follow'
     assert p.locator('link[rel=canonical]').get_attribute('href')=='https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/tools/'
     result_gutter=p.locator('main.wrap').evaluate('e=>parseFloat(getComputedStyle(e).paddingInlineStart)')
     result_hit=p.locator('#search').evaluate('e=>Math.min(e.getBoundingClientRect().width,e.getBoundingClientRect().height)')
     assert result_gutter==(12 if width<=768 else 24) and result_hit>=44,(width,result_gutter,result_hit)
     assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
     p.reload();expect(p.locator('#cards .card').first).to_be_visible(timeout=30000);assert p.locator('#search').input_value()=='Whisper'
     opts=p.locator('#category option').evaluate_all('(xs)=>xs.map(x=>x.value).filter(Boolean)')
     assert len(opts)==len(categories)
     category=opts[0]
     if not p.locator('#category').is_visible():p.locator('.atlas-filter-sheet > summary').click()
     expect(p.locator('#category')).to_be_visible();p.locator('#category').select_option(category);assert qs(p).get('category')==[category]
     p.reload();expect(p.locator('#search')).to_have_value('Whisper');expect(p.locator('#category')).to_have_value(category)
     p.locator('#category').select_option('');p.locator('#search').fill('zzzzxyznone');expect(p.locator('#empty')).to_be_visible(timeout=30000)
     assert qs(p).get('q')==['zzzzxyznone'];p.reload();expect(p.locator('#empty')).to_be_visible(timeout=30000)
     p.locator('#reset-empty').click();expect(p.locator('#cards .card').first).to_be_visible(timeout=30000);assert not qs(p).get('q');assert p.locator('meta#atlas-query-robots').count()==0
     # Back leads to source page, not another fake search route; no reload-generated history entry.
     p.go_back();p.wait_for_url(base+'?lang='+lang);expect(p.locator('#atlas-studio-shell')).to_be_visible()
     assert not errors and not external and not model,(errors,external,model)
     rows.append({'width':width,'lang':lang,'submit':'Enter' if lang=='fa' else 'button','query_cards':current_cards,'catalogue_rows':count,'categories':len(opts),'root_gutter':root_gutter,'submit_hit':hit,'result_gutter':result_gutter,'result_hit':result_hit,'query_deep_reload':'PASS','filter_reload':'PASS','empty_reset':'PASS','back':'PASS','query_noindex':'PASS','canonical_directory':'PASS','external_and_model_requests':len(external)+len(model),'errors':errors})
     p.close()
   # Genuine language-specific text plus unfiltered directory remains source-indexable.
   p=browser.new_page(viewport={'width':390,'height':900});p.goto(base+'?lang=fa');p.locator('#intent-query').fill('تشخیص گفتار فارسی');p.locator('.studio-search-submit').click();p.wait_for_url('**/tools/?*');expect(p.locator('#cards .card').first).to_be_visible(timeout=30000);assert qs(p)['q']==['تشخیص گفتار فارسی'];assert p.locator('#search').input_value()=='تشخیص گفتار فارسی';persian_count=p.locator('#count').inner_text()
   p.goto(base+'tools/?lang=fa');expect(p.locator('#cards .card').first).to_be_visible(timeout=30000);assert p.locator('meta#atlas-query-robots').count()==0
   axe_ids=[]
   if axe:
    p.add_script_tag(path=axe);axe_ids=p.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>v.id)")
   assert not axe_ids,axe_ids
   p.close();browser.close()
 finally:server.shutdown()
 a.receipt.write_text(json.dumps({'scope':'actual packaged standalone results route; dynamic query noindex, no field/index claim; axe recorded supplemental only','rows':rows,'persian_query':persian_count,'canonical_unfiltered_indexable':True,'unfiltered_axe':axe_ids},ensure_ascii=False,indent=2)+'\n')
 print('PASS',len(rows),'standalone search layouts')
if __name__=='__main__':main()
