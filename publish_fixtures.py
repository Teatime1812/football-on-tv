import json, urllib.request
from datetime import datetime,timedelta,timezone
from urllib.parse import urlencode
from pathlib import Path
from zoneinfo import ZoneInfo
now=datetime.now(timezone.utc)
today=now.astimezone(ZoneInfo('Europe/London')).date()
comps={'premier-league':'Premier League','championship':'Championship','uefa-champions-league':'Champions League','champions-league':'Champions League','uefa-europa-league':'Europa League','europa-league':'Europa League','uefa-conference-league':'Conference League','conference-league':'Conference League','fa-cup':'FA Cup','efl-cup':'League Cup','league-cup':'League Cup'}
def service(n):
 for prefix,s in [('sky','Sky Sports'),('now','Sky Sports'),('tnt','TNT Sports'),('hbo max','TNT Sports'),('amazon','Prime Video'),('prime','Prime Video'),('bbc','BBC'),('itv','ITV'),('channel 4','Channel 4'),('channel 5','Channel 5')]:
  if n.lower().startswith(prefix): return s
 return n
fixtures={}
for days in (14,7):
 url='https://livesport.guide/api/public/v1/schedule?'+urlencode({'country':'GB','sport':'football','days':days,'limit':100})
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'FootballOnTV-Personal/0.4','Accept':'application/json'}),timeout=30) as r: data=json.load(r)
 for f in data['fixtures']: fixtures[f['id']]=f
 print('Lookahead',days,'returned',len(data['fixtures']),'dates',sorted({f['kickoffUtc'][:10] for f in data['fixtures']}))

out=[]
for f in fixtures.values():
 comp=comps.get(f['competitionSlug'])
 if not comp: continue
 k=datetime.fromisoformat(f['kickoffUtc'].replace('Z','+00:00'))
 if k<=now or not today<=k.astimezone(ZoneInfo('Europe/London')).date()<today+timedelta(days=14): continue
 if f.get('status','').lower() in ('cancelled','postponed','finished'): continue
 channels=[{'name':c['name'],'service':('Other free-to-air' if c['isFreeToAir'] is True and service(c['name'])==c['name'] and c['name'] not in ('BBC','ITV','Channel 4','Channel 5') else service(c['name'])),'free':c['isFreeToAir']} for c in f['channels'] if c.get('name') and isinstance(c.get('isFreeToAir'),bool) and c.get('confirmed',True) is True]
 if channels and f.get('confirmed',True) is True: out.append({'home':f['homeTeam'],'away':f['awayTeam'],'competition':comp,'kickoff':f['kickoffUtc'],'confirmed':True,'status':'upcoming','channels':channels,'sources':[f['matchUrl']] if f.get('matchUrl') else [],'verification':'single-provider'})
if not out: raise SystemExit('No eligible fixtures; preserving existing listings')
Path('matches.json').write_text(json.dumps({'updatedAt':now.isoformat(),'matches':sorted(out,key=lambda x:x['kickoff']),'note':'Single-provider listings; coverage may be incomplete'},indent=2))
print('Published candidates:',len(out))
