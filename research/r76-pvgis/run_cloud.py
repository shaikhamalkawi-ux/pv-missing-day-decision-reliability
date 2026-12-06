"""R76 frozen PVGIS simulation protocol; execution adapter for isolated GitHub Actions.
PVGIS, European Commission Joint Research Centre (JRC),
https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis_en
Source results are simulated outputs, not field data. No manuscript is modified.
"""
import os, sys, shutil, datetime as dt, hashlib, platform, tempfile
from pathlib import Path
WORK=Path(os.environ.get('R76_OUTPUT','r76-output')).resolve();WORK.mkdir(parents=True,exist_ok=False)
SRC=Path(__file__).resolve().parent
for name in ['dual.py','r66_sweep.py','simulation_core.py','smoke.py']:
    shutil.copy2(SRC/name, WORK/name)
sys.path.insert(0,str(WORK));uploaded={}
RUN_ID='github-actions-'+os.environ.get('GITHUB_RUN_ID','local')
ENGINE_HASHES={'dual.py': '5f833dc9348d75b3b5abcfcf1a8af35093bd1e9f2443906ef37e2b14bc5e8ea4', 'r66_sweep.py': '60b18ca7dade4c9218935656a241c5ef8b220981b0680703c54e5954a3213df9', 'simulation_core.py': 'cb57b9af96cb62c29c42ca457695cfb7f61b36f193cd1c23ecf01e4babf1c0a3', 'smoke.py': 'd0dd15a585beba635ca5840cf39a3dc836e7ed760f980f5abb561077edc0fd34'}
def upload(p):
    p=Path(p);uploaded[p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':p.stat().st_size}
def display(x):print(x.to_string(index=False))

import requests, pandas as pd, traceback, subprocess, zipfile
from simulation_core import *
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
try:
    # Verify embedded original engine and preflight fixture; does not download real data.
    expected_hashes=ENGINE_HASHES
    for n,h in expected_hashes.items(): assert sha(WORK/n)==h,('Engine hash mismatch',n)
    r=subprocess.run([sys.executable,str(WORK/'smoke.py')],cwd=WORK,text=True,capture_output=True,check=True)
    (WORK/'SMOKE_QA.json').write_text(r.stdout);upload(WORK/'SMOKE_QA.json')
    for n in ['dual.py','r66_sweep.py','simulation_core.py','smoke.py']:upload(WORK/n)
    dump(WORK/'PROTOCOL.json',dict(status='FROZEN_BEFORE_SOURCE_ACQUISITION',sites=SITES,arrays=ARRAYS,years=YEARS,api=BASE,endpoint='UTC daily sum of hourly modeled P(W)/1000 at nominal 1 h, 1 kWp variants',c=str(C),t=str(T),gap_days=3,start_positions='first/middle/last',scope='simulation only; not field validation',engine_hashes=expected_hashes,python=platform.python_version(),pandas=pd.__version__,requests=requests.__version__));upload(WORK/'PROTOCOL.json')
    sess=requests.Session();sess.mount('https://',HTTPAdapter(max_retries=Retry(total=3,backoff_factor=2,status_forcelist=[429,500,502,503,504,529],allowed_methods=['GET'])))
    source=[];panels={};results=[];qas={}
    for site in SITES:
        daily={}
        for array in ARRAYS:
            params=source_params(site,array); resp=sess.get(BASE,params=params,timeout=(20,180));resp.raise_for_status()
            fn=WORK/f'{site}_{array}_PVGIS.json';fn.write_bytes(resp.content);upload(fn)
            series,meta=parse_pvgis(fn);daily[array]=series;source.append(dict(site=site,array=array,requested=params,url=resp.url,retrieved_utc=dt.datetime.now(dt.timezone.utc).isoformat(),filename=fn.name,**meta));print(site,array,meta['hours'],'hourly modeled records');time.sleep(1)
        panels[site]=daily
        # Decimal output is exact for raw decimal source powers divided by 1000.
        p=WORK/f'{site}_daily_simulated_index.csv'
        with p.open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['date',*ARRAYS]);w.writerows([d,*[str(Decimal(v.numerator)/Decimal(v.denominator)) for v in (daily[a][d] for a in ARRAYS)]] for d in daily['A'])
        upload(p)
        rows,qa=evaluate(daily,site);results+=rows;qas[site]=qa;print(site,qa)
    dump(WORK/'SOURCE_REGISTER.json',source);upload(WORK/'SOURCE_REGISTER.json')
    pd.DataFrame(results).to_csv(WORK/'MONTH_PAIR_RESULTS.csv',index=False);upload(WORK/'MONTH_PAIR_RESULTS.csv')
    # Aggregations preserve exact counts including fractional random expectations.
    countcols=['opportunities','truth_defined','truth_below','issued','wrong','correct_below','BELOW','NOT BELOW','UNRESOLVED','HOLD'];summ=[]
    df=pd.DataFrame(results)
    for (site,policy),g in df.groupby(['site','policy'],sort=False):
        v={k:sum(F(x) for x in g[k]) for k in countcols}
        summ.append(dict(site=site,policy=policy,**{k:str(x) for k,x in v.items()},coverage_pct=float(100*v['issued']/v['opportunities']),below_recall_pct=float(100*v['correct_below']/v['truth_below']) if v['truth_below'] else None,pair_equal_coverage_pct=float(g.coverage_pct.mean()),pair_equal_below_recall_pct=float(g.below_recall_pct.dropna().mean()) if g.below_recall_pct.notna().any() else None,below_recall_defined_pairs=int(g.below_recall_pct.notna().sum())))
    pd.DataFrame(summ).to_csv(WORK/'SITE_POLICY_SUMMARY.csv',index=False);upload(WORK/'SITE_POLICY_SUMMARY.csv');display(pd.DataFrame(summ))
    assert len(source)==8 and all(x['hours']==17520 for x in source) and all(v['month_pairs']==23 and v['masks']==3312 for v in qas.values())
    assert all(F(x['wrong'])==0 for x in summ if x['policy'] in POLICIES)
    dump(WORK/'SIMULATION_QA.json',dict(status='PASS_SIMULATION_ONLY',sites=qas,source_files=len(source),hourly_model_values=sum(x['hours'] for x in source),no_issued_certificate_disagreements=True,claims='Only model-generated data and conditional decision invariance; no field, fault or financial validation'));upload(WORK/'SIMULATION_QA.json')
    dump(WORK/'FILE_MANIFEST.json',uploaded.copy());upload(WORK/'FILE_MANIFEST.json')
    with zipfile.ZipFile(WORK/'R76_PVGIS_SIMULATION_EVIDENCE.zip','w',zipfile.ZIP_DEFLATED) as zz:
        for n in uploaded:zz.write(WORK/n,n)
    with zipfile.ZipFile(WORK/'R76_PVGIS_SIMULATION_EVIDENCE.zip') as zz:
        assert zz.testzip() is None
        for n,v in uploaded.items():assert hashlib.sha256(zz.read(n)).hexdigest()==v['sha256']
    upload(WORK/'R76_PVGIS_SIMULATION_EVIDENCE.zip')
    dump(WORK/'READY_FOR_CHATGPT.json',dict(status='PASS_SIMULATION_ONLY',run_id=RUN_ID,run_url=os.environ.get('GITHUB_SERVER_URL','https://github.com')+'/'+os.environ.get('GITHUB_REPOSITORY','')+'/actions/runs/'+os.environ.get('GITHUB_RUN_ID',''),adoption='HOLD until independent review; R75-EP8 unchanged',outputs=uploaded.copy()));upload(WORK/'READY_FOR_CHATGPT.json');print('PASS (simulation only)', RUN_ID)
except Exception as e:
    dump(WORK/'FAILED_GATE.json',dict(status='HOLD',reason=str(e),traceback=traceback.format_exc(),outputs_already_saved=uploaded.copy()));upload(WORK/'FAILED_GATE.json');raise

