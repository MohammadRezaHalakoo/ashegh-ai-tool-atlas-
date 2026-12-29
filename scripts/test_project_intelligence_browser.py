"""Bilingual project-intelligence browser gate, not tool installation or runtime acceptance."""
import functools,json,os,threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT.parent)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/{ROOT.name}/project-bootstrap/'
    samples=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('ATLAS_CHROMIUM'),args=['--no-sandbox'])
            for width in (320,360,390,768,1280,1440):
                page=browser.new_page(viewport={'width':width,'height':900})
                errors=[];outside=[]
                page.on('pageerror',lambda e: errors.append(str(e)))
                page.on('request',lambda r:outside.append(r.url) if not r.url.startswith(base.split('/project-bootstrap/')[0]+'/') else None)
                page.goto(base,wait_until='networkidle')
                assert page.locator('#wizard-status').inner_text().startswith('Step 1')
                expect(page.locator('#config-title')).to_be_visible()
                expect(page.locator('#blueprint-title')).to_be_hidden()
                page.locator('#wizard-next').click()
                expect(page.locator('#blueprint-title')).to_be_visible()
                page.locator('#wizard-all').click()
                expect(page.locator('#config-title')).to_be_visible()

                # The optional view is closed, expandable by keyboard, data-backed and localized.
                overview=page.locator('#bootstrap-overview')
                assert not overview.evaluate('el => el.open')
                summary=page.locator('#overview-toggle')
                summary.focus()
                summary.press('Enter')
                assert overview.evaluate('el => el.open')
                cfg=page.locator('#bootstrap-data').evaluate('el => JSON.parse(el.textContent)')
                for suffix,count in {'profiles':len(cfg['profiles']),'blueprints':len(cfg['projectBlueprints']),'security':len(cfg['securityOverlay']['common']),'seo':len(cfg['seoOverlay']['platforms'])}.items():
                    expect(page.locator(f'#overview-{suffix}-count')).to_have_text(str(count))
                expect(page.locator('#overview-security-hint')).to_contain_text('HOLD')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                page.locator('#language').click()
                expect(page.locator('#overview-title')).to_have_text('برنامه‌ریزی پروژه در یک نگاه')
                assert overview.evaluate('el => el.open')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                page.locator('#language').click()
                expect(page.locator('#overview-title')).to_have_text('Plan your project at a glance')
                # Keep the new view open for the existing bilingual axe check.
                page.locator('#profiles').select_option(['fullstack'])
                page.locator('#blueprint-select').select_option('fullstack-fastapi-react')
                page.locator('#blueprint-tier').select_option('production')
                d0=json.loads(page.locator('#blueprint-draft').input_value())
                team0=json.loads(page.locator('#team-draft').input_value())
                assert team0['schema_version']=='atlas-team-ownership/v1'
                assert team0['blueprint_id']=='fullstack-fastapi-react'
                assert team0['primary_hat']=='product-stream'
                assert team0['mode']=='solo' and len(team0['security_controls'])==25
                assert team0['release_status']=='HOLD' and team0['installation_authorized'] is False
                page.locator('#team-mode').select_option('enterprise')
                page.locator('#team-customer').check()
                team1=json.loads(page.locator('#team-draft').input_value())
                assert team1['mode']=='enterprise' and team1['customer_delivery'] is True
                assert any(x['id']=='customer-delivery-interface' for x in team1['deliverables'])
                assert len(team1['hat_types'])==4
                assert d0['tier']=='production' and d0['installation_authorized'] is False
                page.locator('#seo-platform').select_option('wordpress')
                expect(page.locator('#seo-platform-checks')).to_contain_text('wp_robots')
                seo0=json.loads(page.locator('#seo-draft').input_value())
                assert seo0['platform']=='wordpress' and seo0['indexing_status']=='UNKNOWN'
                page.locator('#language').click()
                expect(page.locator('#seo-platform')).to_have_value('wordpress')
                expect(page.locator('#blueprint-select')).to_have_value('fullstack-fastapi-react')
                assert json.loads(page.locator('#blueprint-draft').input_value())==d0
                assert json.loads(page.locator('#team-draft').input_value())==team1
                expect(page.locator('#team-title')).to_have_text('تیم و مالکیت تحویل · پیش‌نویس آموزشی')
                assert json.loads(page.locator('#seo-draft').input_value())==seo0
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                page.locator('#language').click()
                page.locator('#seo-platform').select_option('next-ssr')
                expect(page.locator('#seo-platform-checks')).to_contain_text('Metadata API')
                page.locator('#profiles').select_option(['ai'])
                expect(page.locator('#blueprint-select')).to_have_value('ai-agent-rag')
                assert not page.locator('#stack-extra').evaluate('el => el.open')
                page.locator('#stack-extra > summary').click()
                page.locator('#stack-host').select_option('codex')
                page.locator('#stack-compute').select_option('cpu_only')
                page.locator('#stack-data').select_option('private')
                page.locator('#stack-network').select_option('offline')
                page.locator('input[value="github:github/spec-kit"]').check()
                page.locator('input[value="github:ollama/ollama"]').check()
                expect(page.locator('#stack-sdd')).to_be_visible()
                expect(page.locator('#stack-fit')).to_contain_text('private data')
                d=json.loads(page.locator('#stack-draft').input_value())
                assert d['environment']=={'host':'codex','compute':'cpu_only','data':'private','network':'offline'}
                assert d['installation_authorized'] is False
                assert len(d['candidates'])==2 and len(d['sdd'])==5
                assert all(x['runtime_status']=='NOT_RUN' and x['version_pin']=='NOT_SELECTED' for x in d['candidates'])
                documented=next(x for x in d['candidates'] if x['id']=='github:github/spec-kit')
                assert documented['source_evidence']['source_pin']=='de21c84401dca640007d5b741e054ae6fd210b4f'
                assert 'MISSING_PUBLIC_PIN_REVIEW' in d['review_flags']
                expect(page.locator('#language')).to_have_accessible_name('فارسی — Change language')
                page.locator('#language').click()
                expect(page.locator('#language')).to_have_accessible_name('English — تغییر زبان')
                expect(page.locator('html')).to_have_attribute('dir','rtl')
                expect(page.locator('#stack-host')).to_have_value('codex')
                expect(page.locator('input[value="github:github/spec-kit"]')).to_be_checked()
                expect(page.locator('#stack-fit')).to_contain_text('خصوصی')
                assert json.loads(page.locator('#stack-draft').input_value())==d
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                violations=None
                if os.environ.get('ATLAS_AXE_PATH'):
                    page.add_script_tag(path=os.environ['ATLAS_AXE_PATH'])
                    axe=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
                    violations=[{'id':v['id'],'targets':[n['target'] for n in v['nodes']]} for v in axe['violations']]
                    assert not violations,violations
                page.locator('#profiles').select_option(['security'])
                expect(page.locator('#stack-sdd')).to_be_hidden()
                assert not json.loads(page.locator('#stack-draft').input_value())['candidates']
                page.locator('#profiles').select_option(['mobile'])
                expect(page.locator('#blueprint-select')).to_have_value('mobile-expo-react-native')
                assert page.locator('#blueprint-select option').count()==1
                page.locator('#blueprint-tier').select_option('mvp')
                mobile0=json.loads(page.locator('#blueprint-draft').input_value())
                assert mobile0['tier']=='mvp' and mobile0['token_minimal']['fa'] and mobile0['installation_authorized'] is False
                expect(page.locator('#blueprint-token-minimal')).to_contain_text('یک صفحه')
                page.locator('#blueprint-tier').select_option('production')
                mobile1=json.loads(page.locator('#blueprint-draft').input_value())
                assert mobile1['tree'][:len(mobile0['tree'])]==mobile0['tree'] and len(mobile1['tree'])>len(mobile0['tree'])
                page.locator('#language').click()
                expect(page.locator('#blueprint-token-minimal')).to_contain_text('One screen')
                assert json.loads(page.locator('#blueprint-draft').input_value())==mobile1
                page.locator('#profiles').select_option(['backend'])
                page.locator('#blueprint-select').select_option('api-contract-openapi')
                api=json.loads(page.locator('#blueprint-draft').input_value())
                assert api['blueprint_id']=='api-contract-openapi' and api['runtime_status']=='NOT_RUN'
                assert {'contracts/openapi.yaml','tests/contract/','tests/integration/'} <= {t['path'] for t in api['tree']}
                assert api['source_references'][0]['reference_blobs'][0]['path']=='versions/3.1.0.md'
                page.locator('#blueprint-select').select_option('wordpress-block-theme')
                wp=json.loads(page.locator('#blueprint-draft').input_value())
                assert wp['runtime_status']=='NOT_RUN' and wp['installation_authorized'] is False
                page.locator('#seo-platform').select_option('wordpress')
                seo=json.loads(page.locator('#seo-draft').input_value())
                assert seo['platform']=='wordpress' and seo['indexing_status']=='UNKNOWN'
                page.locator('#language').click()
                expect(page.locator('#blueprint-select')).to_have_value('wordpress-block-theme')
                assert json.loads(page.locator('#blueprint-draft').input_value())==wp
                assert json.loads(page.locator('#seo-draft').input_value())==seo
                security=json.loads(page.locator('#security-draft').input_value())
                assert security['mandatory'] is True and security['release_status']=='HOLD'
                assert len(security['common'])==7 and len(security['layers'])==9
                assert all(g['status']=='NOT_RUN' for g in security['common'])
                expect(page.locator('#security-title')).to_have_text('پذیرش اجباری امنیت')
                expect(page.locator('#security-release')).to_contain_text('HOLD')
                page.locator('#profiles').select_option(['frontend'])
                frontend=json.loads(page.locator('#security-draft').input_value())
                assert frontend['profiles']==['frontend']
                assert next(l for l in frontend['layers'] if l['id']=='supply-chain')['applicability']=='REQUIRED'
                assert next(l for l in frontend['layers'] if l['id']=='cloud')['applicability']=='REVIEW_REQUIRED'
                page.locator('#blueprint-select').select_option('wordpress-block-theme')
                forced=json.loads(page.locator('#security-draft').input_value())
                assert forced['blueprint_id']=='wordpress-block-theme'
                assert next(l for l in forced['layers'] if l['id']=='database')['applicability']=='REQUIRED'
                page.locator('#source').fill('/tmp/reviewed-skill')
                assert 'امنیت اجباری' in page.locator('#prompt').input_value()
                assert 'canonical' in page.locator('#prompt').input_value()
                expect(page.locator('#blueprint-execution-title')).to_have_text('مسیر اجرای canonical در Codex')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                assert not errors,errors
                assert not outside,outside
                samples.append({'width':width,'checks':'PASS','axe_violations':violations,'page_errors':errors,'off_origin_requests':outside})
                page.close()
            browser.close()
    finally:server.shutdown()
    Path('phase5-browser-receipt.json').write_text(json.dumps({'samples':samples,'scope':'local static form; not WCAG certification or actual tool compatibility'},indent=2)+'\n')
    print('PASS six viewports; bilingual, scope, field state, evidence, data boundary, SDD')
if __name__=='__main__':main()
