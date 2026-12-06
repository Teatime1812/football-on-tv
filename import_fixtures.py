import json, urllib.request, re
from datetime import datetime,timedelta,timezone
from urllib.parse import urlencode
from pathlib import Path
now=datetime.now(timezone.utc)
def get(base,params):
 with urllib.request.urlopen(urllib.request.Request(base+'?'+urlencode(params),headers={'User-Agent':'FootballOnTV-Personal/0.3','Accept':'application/json'}),timeout=30) as r: return json.load(r)
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower().replace(' hd',''))
def dt(s): return datetime.fromisoformat(s.replace('Z','+00:00'))
def service(n):
 for prefix,s in [('sky','Sky Sports'),('now','Sky Sports'),('tnt','TNT Sports'),('hbo max','TNT Sports'),('amazon','Prime Video'),('prime','Prime Video'),('bbc','BBC'),('itv','ITV'),('channel 4','Channel 4'),('channel 5','Channel 5')]:
  if n.lower().startswith(prefix): return s
 return 'Other free-to-air' if n.lower().startswith(('s4c','st v')) else n
comps={'premier-league':'Premier League','championship':'Championship','uefa-champions-league':'Champions League','champions-league':'Champions League','uefa-europa-league':'Europa League','europa-league':'Europa League','uefa-conference-league':'Conference League','conference-league':'Conference League','fa-cup':'FA Cup','efl-cup':'League Cup','league-cup':'League Cup'}
fixtures={}
programmes={}
for i in range(14):
 day=(now+timedelta(days=i)).date().isoformat()
 a=get('https://livesport.guide/api/public/v1/schedule',{'country':'GB','sport':'football','date':day,'limit':100})
 for f in a['fixtures']: fixtures[f['id']]=f
 b=get('https://www.ontvnow.co.uk/api/v1/listings',{'q':'football','limit':100,'from':day+'T00:00:00Z','to':day+'T23:59:59Z'})
 for p in b['data']: programmes[p['id']]=p
out=[]
for f in fixtures.values():
 comp=comps.get(f['competitionSlug'])
 if not comp: continue
 k=dt(f['kickoffUtc'])
 if not now<=k<now+timedelta(days=14): continue
 channels=[]; sources={f['matchUrl']}
 for c in f['channels']:
  for p in programmes.values():
   name=p['channel']['name']; desc=(p['title']+' '+(p.get('description') or '')).lower()
   if 'radio' in name.lower() or p.get('is_repeat') or p.get('content_type')=='movie' or any(x in desc for x in ['highlights','commentary','replay']): continue
   if not p.get('is_live') or norm(name)!=norm(c['name']): continue
   if not all(norm(t) in norm(desc) for t in [f['homeTeam'],f['awayTeam']]): continue
   if not dt(p['starts_at'])<=k<dt(p['ends_at']) or k-dt(p['starts_at'])>timedelta(minutes=90): continue
   channels.append({'name':c['name'],'service':service(c['name']),'free':c['isFreeToAir']});sources.add(p['url']);break
 if channels: out.append({'home':f['homeTeam'],'away':f['awayTeam'],'competition':comp,'kickoff':f['kickoffUtc'],'confirmed':True,'status':'upcoming','channels':channels,'sources':sorted(sources)})
print('Unique fixtures:',len(fixtures),'unique programmes:',len(programmes),'cross-checked matches:',len(out),'fixture dates:',sorted({f['kickoffUtc'][:10] for f in fixtures.values()}))
Path('candidate-matches.json').write_text(json.dumps({'updatedAt':now.isoformat(),'matches':out},indent=2))
