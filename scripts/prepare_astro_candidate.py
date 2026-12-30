"""Public-only package and Astro overlay. Keep generated evidence routes byte-identical.
No network, no private paths, no deployment.
"""
from pathlib import Path
import argparse, hashlib, json, re, shutil
import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlparse
ROOT=Path(__file__).resolve().parents[1]
PAGES_PREFIX='/ashegh-ai-tool-atlas-/'
OVERLAYS=('index.html','tools/index.html','ecosystem/graph/index.html')
PUBLIC_DATA=('public_examples.json','public_evidence.json','public_pinned_evidence.json','public_documented_claims.json','public_facet_index.json','free_ai_model_api.json','source_metadata.json','discovery_studio_evidence.json')
SEMANTIC=('index.html','ui.js','semantic-worker.js','atlas-core.js','source_manifest.json','atlas-semantic-index.json','atlas-semantic-vectors.bin')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(stage):return {str(p.relative_to(stage)):digest(p) for p in stage.rglob('*') if p.is_file()}
def prepare(stage):
    if stage.exists():raise SystemExit('Expected new empty candidate directory')
    stage.mkdir(parents=True)
    for name in ('assets','free-ai-api','project-bootstrap','ecosystem','compare','tools'):
        shutil.copytree(ROOT/name,stage/name)
    (stage/'data').mkdir()
    for name in PUBLIC_DATA:
        p=ROOT/'data'/name
        if p.exists():shutil.copyfile(p,stage/'data'/name)
        elif name!='source_metadata.json':raise RuntimeError('Missing public data '+name)
    (stage/'semantic').mkdir()
    for name in SEMANTIC:shutil.copyfile(ROOT/'semantic'/name,stage/'semantic'/name)
    if (ROOT/'semantic/runtime').exists():shutil.copytree(ROOT/'semantic/runtime',stage/'semantic/runtime')
    for name in ('index.html','robots.txt','sitemap.xml'):shutil.copyfile(ROOT/name,stage/name)
# Match only the established, same-origin atlas.css stylesheet link. Never alter
# other assets, link targets, page text or pre-existing unrelated query strings.
CSS_LINK=re.compile(rb'(<link\\b[^>]*?\\brel="stylesheet"[^>]*?\\bhref=")((?:/ashegh-ai-tool-atlas-/|(?:\\.\\./)*)assets/atlas\\.css)(?:\\?v=[0-9a-f]{12,64})?("[^>]*>)')
CSS_TAG=re.compile(rb'<link\\b[^>]*atlas\\.css[^>]*>')
PUBLIC_CSS='https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/assets/atlas.css'
def version_css(original,url,version):
    assert re.fullmatch(rb'[0-9a-f]{12}',version),version
    original_tags=[m.group(0) for m in CSS_LINK.finditer(original)]
    assert len(original_tags)==len(CSS_TAG.findall(original)),('stylesheet source drift',url)
    def replace(m):
        assert urljoin(url,m.group(2).decode('ascii'))==PUBLIC_CSS,('stylesheet target drift',url)
        return m.group(1)+m.group(2)+b'?v='+version+m.group(3)
    updated=CSS_LINK.sub(replace,original)
    matches=list(CSS_LINK.finditer(updated))
    assert len(matches)==len(original_tags),url
    assert all(b'?v='+version+b'"' in m.group(0) for m in matches),url
    tags=iter(original_tags)
    assert CSS_LINK.sub(lambda m:next(tags),updated)==original,('non-stylesheet byte drift',url)
    return updated,len(matches)
def overlay(stage):
    before=snapshot(stage)
    dist=ROOT/'dist'
    for name in OVERLAYS:
        p=dist/name
        text=p.read_text()
        if name=='ecosystem/graph/index.html':
            assert 'astro-island' in text and 'id="graph-controls"' in text and 'knowledge-graph.js' not in text,name
        else:assert 'atlas-react-ready' in text and 'AtlasReactCards' in text and 'id="cards"' in text,name
        shutil.copyfile(p,stage/name)
    assert not (stage/'_astro').exists()
    shutil.copytree(dist/'_astro',stage/'_astro')
    after=snapshot(stage)
    changed={k for k in before if before[k]!=after.get(k)}
    additions=set(after)-set(before)
    assert changed==set(OVERLAYS),changed
    assert additions and all(k.startswith('_astro/') for k in additions),additions
    rows=json.loads((stage/'data/public_examples.json').read_text())['items']
    ids={x['id'] for x in rows};assert len(ids)==len(rows)
    for identifier in ids:
        path='tools/'+identifier[7:].replace('/','--').lower()+'.html'
        assert (stage/path).is_file() and before[path]==after[path],path
    tree=ET.parse(stage/'sitemap.xml')
    urls=[x.text for x in tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    assert len(urls)==len(set(urls))
    for url in urls:
        u=urlparse(url);assert u.scheme=='https' and u.netloc=='mohammadrezahalakoo.github.io' and u.path.startswith(PAGES_PREFIX),url
        rel=u.path[len(PAGES_PREFIX):]
        if not rel or rel.endswith('/'):rel+='index.html'
        assert (stage/rel).is_file(),url
    # All public sitemap HTML pages receive exactly one same-origin compact nav enhancement.
    # Preserve the earlier evidence parity check; this separate additive transformation
    # verifies original bytes by removing exactly the injected tag.
    marker=b'<script src="/ashegh-ai-tool-atlas-/assets/atlas-mobile-compact.js" defer></script>'
    nav_touched=0
    css_digest=digest(stage/'assets/atlas.css');css_version=css_digest[:12].encode('ascii')
    css_pages=0;css_links=0;css_skipped=[]
    for url in urls:
        u=urlparse(url);rel=u.path[len(PAGES_PREFIX):]
        if not rel or rel.endswith('/'):rel+='index.html'
        p=stage/rel;original=p.read_bytes()
        assert marker not in original and original.count(b'</body>')==1,rel
        styled,link_count=version_css(original,url,css_version)
        if link_count:css_pages+=1;css_links+=link_count
        else:css_skipped.append(rel)
        modified=styled.replace(b'</body>',marker+b'</body>')
        assert modified.replace(marker,b'',1)==styled and modified.count(marker)==1,rel
        p.write_bytes(modified);nav_touched+=1
    assert nav_touched==len(urls)
    assert css_pages+len(css_skipped)==len(urls) and css_pages>0
    receipt={'navigation_only_html':nav_touched,'shared_css_sha256':css_digest,'shared_css_version':css_version.decode('ascii'),'shared_css_versioned_pages':css_pages,'shared_css_versioned_links':css_links,'shared_css_skipped_pages':css_skipped,'navigation_only_marker_sha256':hashlib.sha256(marker).hexdigest(),'status':'LOCAL_PACKAGE_PARITY' ,'public_rows':len(rows),'unique_sitemap_urls':len(urls),'preserved_files':len(before)-len(changed),'changed':{k:{'before':before[k],'after':after[k]} for k in sorted(changed)},'compiled_assets':{k:{'sha256':after[k],'bytes':(stage/k).stat().st_size} for k in sorted(additions)},'semantic_runtime_present':(stage/'semantic/runtime').is_dir()}
    print(json.dumps(receipt,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stage',type=Path,required=True)
    p.add_argument('--prepare',action='store_true',help='Create public-only package locally before overlay')
    a=p.parse_args()
    if a.prepare:prepare(a.stage)
    else:assert a.stage.is_dir(),'Existing official packaging directory required'
    overlay(a.stage)
