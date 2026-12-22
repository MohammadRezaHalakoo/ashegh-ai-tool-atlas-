import re,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class AtlasUXTests(unittest.TestCase):
 def test_ui_contract(self):
  page=(ROOT/'index.html').read_text()
  for val in ('id="atlas-lang"','id="atlas-load-more"','aria-controls="cards"','id="atlas-ui-i18n"','AtlasUX.dynamicControls()','AtlasUX.refreshPagination()','AtlasUX.selectPage(','id="category-suggestions"','id="deployment"','id="platform"','id="basis"'): self.assertIn(val,page)
  self.assertIn('html[data-atlas-ui][dir=rtl]',(ROOT/'assets/atlas.css').read_text())
  self.assertIn('Original catalogue descriptions remain in their source language',page)
 def test_language_selection_and_pagination(self):
  page=(ROOT/'index.html').read_text(); core=re.search(r'<script id="atlas-ui-i18n">([\s\S]*?)</script>',page).group(1)
  checks=r"""
const assert=require('node:assert/strict');const api=AtlasUX;
const url=api.languageURL('https://example.test/?q=asr&category=Speech+%26+Audio#catalogue','fa');
assert.equal(new URL(url).searchParams.get('q'),'asr');assert.equal(new URL(url).searchParams.get('category'),'Speech & Audio');assert.equal(new URL(url).searchParams.get('lang'),'fa');assert.equal(new URL(api.languageURL(url,'en')).searchParams.has('lang'),false);assert.equal(api.languageFromURL('?lang=fa'),'fa');
const items=Array.from({length:401},(_,i)=>i);assert.equal(api.selectPage(items,'a').length,36);api.more();assert.equal(api.selectPage(items,'a').length,72);api.setLang('fa');assert.equal(api.selectPage(items,'a').length,72);assert.equal(api.selectPage(items,'b').length,36);assert.equal(api.category('Speech & Audio'),'گفتار و صوت');assert.ok(api.countLine(401,36,401).includes('401 ابزار منطبق'));assert.ok(api.intentNote({id:'speech',label:'Speech'},{languageUnverified:true}).includes('پشتیبانی زبان فارسی تأیید نشده'));api.setLang('en');assert.equal(api.category('Speech & Audio'),'Speech & Audio');assert.ok(api.countLine(401,36,401).includes('401 matching tools'));
"""
  subprocess.run(['node','-e',core+'\n'+checks],check=True,cwd=ROOT)
