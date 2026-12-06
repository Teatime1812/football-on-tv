import urllib.request,json,datetime,pathlib
from urllib.parse import urlencode
now=datetime.datetime.now(datetime.timezone.utc)
urls={'football':'https://livesport.guide/api/public/v1/schedule?'+urlencode(dict(country='GB',sport='football',days=14,limit=100)), 'tv':'https://www.ontvnow.co.uk/api/v1/listings?'+urlencode({'q':'football','limit':100,'from':now.isoformat(),'to':(now+datetime.timedelta(days=7)).isoformat()})}
report={}
for name,url in urls.items():
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'FootballOnTV-Personal/0.2','Accept':'application/json'}),timeout=30) as r: data=json.load(r)
  report[name]={'ok':True,'response':data}
 except Exception as e: report[name]={'ok':False,'error':str(e)}
pathlib.Path('provider-diagnostics.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:{'ok':v['ok'],'error':v.get('error')} for k,v in report.items()},indent=2))
if not all(v['ok'] for v in report.values()): raise SystemExit(1)
