"""Read-only operational checks. GitHub token is sent only to GitHub API."""
import json,os,urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime,timezone,timedelta
from html.parser import HTMLParser
from urllib.parse import urlsplit
REPO=os.environ.get('REPOSITORY','MohammadRezaHalakoo/ashegh-ai-tool-atlas-')
BASE='https://mohammadrezahalakoo.github.io/ashegh-ai-tool-atlas-/'
TOKEN=os.environ.get('GH_TOKEN','')
KEY_ROUTES=('', 'tools/', 'compare/', 'project-bootstrap/', 'free-ai-api/', 'ecosystem/', 'ecosystem/graph/', 'ecosystem/freshness/', 'ecosystem/topics/')
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
class Meta(HTMLParser):
    def __init__(self):super().__init__();self.canonical=[];self.descriptions=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a.get('href'))
        if tag=='meta' and a.get('name')=='description':self.descriptions.append(a.get('content'))
def parse_sitemap(raw):
    urls=[e.text for e in ET.fromstring(raw).iter(NS+'loc')]
    if len(set(urls))!=len(urls) or not all(u and u.startswith(BASE) and not urlsplit(u).query and not urlsplit(u).fragment for u in urls):raise ValueError('Sitemap contains duplicate, foreign or noncanonical URLs')
    if any(BASE+r not in urls for r in KEY_ROUTES):raise ValueError('Sitemap omits required site route')
    return urls
def verify_meta(raw,url):
    m=Meta();m.feed(raw)
    if m.canonical!=[url] or len(m.descriptions)!=1 or not m.descriptions[0].strip():raise ValueError('Missing/mismatched canonical or description: '+url)
def freshness(rows,now):
    observed=[];unk=0
    for row in rows:
        stamp=row.get('source_checked_at')
        if not stamp:unk+=1;continue
        parsed=datetime.fromisoformat(stamp.replace('Z','+00:00'))
        if parsed.tzinfo is None or parsed>now:raise ValueError('Invalid source observation timestamp')
        observed.append(parsed)
    return {'dated':len(observed),'unknown':unk,'older_than_7d':sum(dt<now-timedelta(days=7) for dt in observed),'latest':max(observed).isoformat() if observed else None}
def github_json(url):
    if urlsplit(url).netloc!='api.github.com':raise ValueError('Not GitHub API')
    headers={'Accept':'application/vnd.github+json','User-Agent':'atlas-health-check'}
    if TOKEN:headers['Authorization']='Bearer '+TOKEN
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=25) as r:return json.load(r)
def public_text(route):
    # No Authorization or cookies on public Pages requests.
    url=BASE+route
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'atlas-health-check'}),timeout=20) as r:
        if r.status!=200 or not r.url.startswith(BASE):raise ValueError('Unexpected public response: '+route)
        return r.read(8_000_000).decode('utf-8')
def main():
    now=datetime.now(timezone.utc);failures=[]
    for workflow in ['daily-discovery.yml','source-metadata.yml','pages.yml']:
        try:
            runs=github_json(f'https://api.github.com/repos/{REPO}/actions/workflows/{workflow}/runs?per_page=12').get('workflow_runs',[])
            recent=[x for x in runs if x.get('conclusion')=='success' and datetime.fromisoformat(x['created_at'].replace('Z','+00:00'))>now-timedelta(hours=48)]
            if not recent:failures.append(workflow+': no successful run in last 48h')
            print(workflow,'successful recent runs',len(recent))
        except Exception as exc:failures.append(workflow+': '+type(exc).__name__)
    try:print('Sitemap canonical routes:',len(parse_sitemap(public_text('sitemap.xml'))))
    except Exception as exc:failures.append('Sitemap: '+str(exc))
    for route in KEY_ROUTES:
        try:verify_meta(public_text(route),BASE+route);print('HTTP and metadata OK:',route or '/')
        except Exception as exc:failures.append('Public route '+route+': '+str(exc))
    try:
        info=freshness(json.loads(public_text('data/public_evidence.json'))['items'],now);print('Metadata freshness (not runtime):',json.dumps(info))
        if info['latest'] is None or datetime.fromisoformat(info['latest'])<now-timedelta(days=7):failures.append('No source snapshot in last 7 days')
    except Exception as exc:failures.append('Metadata coverage: '+str(exc))
    if failures:raise SystemExit('\n'.join(failures))
    print('Atlas operations checks passed; no uptime or external indexing claim')
if __name__=='__main__':main()
