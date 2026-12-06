from simulation_core import *
from tempfile import TemporaryDirectory
with TemporaryDirectory() as td:
 p=Path(td)/'x.json'; ts=pd.date_range('2022-01-01 00:30','2022-01-02 23:30',freq='h',tz='UTC');dump(p,{'inputs':{'meteo_data':{'radiation_db':'PVGIS-ERA5'}},'outputs':{'hourly':[{'time':d.strftime('%Y%m%d:%H%M'),'P':10.5} for d in ts]}});d,m=parse_pvgis(p,ts);assert list(d.values())==[F(252,1000)]*2
 bad=json.loads(p.read_text());bad['outputs']['hourly'].pop();dump(p,bad)
 try:parse_pvgis(p,ts);raise RuntimeError('Missing-grid check failed')
 except AssertionError:pass
 dates=pd.date_range('2022-01-01','2022-02-28');daily={a:{d.strftime('%Y-%m-%d'):F(40+j*2+(d.day%5),10) for d in dates} for j,a in enumerate(ARRAYS)}
 rows,qa=evaluate(daily,'SMOKE_TEST_ONLY');assert qa['masks']==144 and len(rows)==9 and all(F(r['wrong'])==0 for r in rows if r['policy'] in POLICIES)
 print(json.dumps({'status':'PASS','fixture_only':True,**qa,'policy_rows':len(rows)}))
