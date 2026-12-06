from pathlib import Path
from fractions import Fraction as F
import random, subprocess, json, hashlib, os
from playwright.sync_api import sync_playwright
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from dual import sweep, brute
P=Path(__file__).parent
source=(P/'two-period.html').read_text()
(P/'engine.js').write_text(source.split('<script id="engine">')[1].split('</script>')[0]+'\nmodule.exports={analyze};\n')
rng=random.Random(7520261206)
cases=[]
for i in range(1200):
    j=rng.randrange(2,9)
    A=[F(rng.randrange(0,1001),10) for _ in range(j)]
    L=[F(rng.randrange(0,1001),10) for _ in range(j)]
    if i%7==0:A=[F(rng.choice([0,19,20,40])) for _ in A]; L=[F(rng.choice([0,19,20,40])) for _ in L]
    U=[rng.choice([None,a,a+F(rng.randrange(81),10)]) for a in A]
    V=[rng.choice([None,l,l+F(rng.randrange(81),10)]) for l in L]
    c=rng.choice(['100','95','90','97.5','50']);t=rng.choice(['100','95','90','50'])
    def s(v):return '' if v is None else str(float(v))
    rows=[[str(k),s(A[k]),s(U[k]),s(L[k]),s(V[k])] for k in range(j)]
    cases.append(dict(rows=rows,c=c,t=t))
# explicitly test exact threshold, empty peer, zero, infinite endpoints, full roster maximum
for r in [ [['A','100','100','95','95'],['B','100','100','100','100']], [['A','100','100','94','94'],['B','100','100','100','100']], [['A','100','100','95',''],['B','100','100','100','100']], [['A','100','100','0',''],['B','100','100','100','100']], [['A','100','100','100','100'],['B','0','','100','100']], [[str(i),'0','','100','100'] for i in range(14)]]:cases.append(dict(rows=r,c='95',t='95'))
node="const {analyze}=require('./engine.js');let x=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(x.map(z=>analyze(z.rows,z.c,z.t))));"
actual=json.loads(subprocess.run(['node','-e',node],input=json.dumps(cases),capture_output=True,text=True,check=True,cwd=P).stdout)
statusnames={0:'UNRESOLVED',1:'BELOW',2:'NOT BELOW',3:'HOLD'}
focus=0;groups=0;bound_checks=0
for i,(case,js) in enumerate(zip(cases,actual)):
    x=case['rows'];A=[F(r[1]) for r in x];U=[F(r[2]) if r[2] else None for r in x];L=[F(r[3]) for r in x];V=[F(r[4]) if r[4] else None for r in x];c=F(case['c'])/100;t=F(case['t'])/100
    expected,g=brute(A,U,L,V,c,t); independent=sweep(A,U,L,V,c,t)
    assert expected==independent,(i,expected,independent)
    assert len(g)==js['groups'];groups+=1
    for k,((status,lo,hi),row) in enumerate(zip(expected,js['rows'])):
        assert statusnames[status]==row['status'],(i,k,status,row)
        focus+=1
        if status==3:assert row['lower'] is None and row['upper'] is None;continue
        def f(r):return None if r is None else F(int(r['numerator']),int(r['denominator']))
        assert f(row['lower'])==(F(0) if hi is None else 100*L[k]/hi),(i,k,row)
        assert f(row['upper'])==(None if V[k] is None else 100*V[k]/lo),(i,k,row)
        bound_checks+=2
checks=[];errors=[];req=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1280,'height':1000},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:req.append(r.url) if r.url.startswith(('http://','https://')) else None)
    p.set_content(source,wait_until='load');p.locator('#example').click();assert p.locator('#result').is_visible();assert p.locator('#output tr').nth(2).locator('td').nth(1).inner_text()=='UNRESOLVED';checks.append('synthetic example initial');p.screenshot(path=str(P/'two_period_initial.png'),full_page=True)
    p.locator('#restore').click();assert p.locator('#output tr').nth(2).locator('td').nth(1).inner_text()=='BELOW';checks.append('known synthetic total resolves C');p.screenshot(path=str(P/'two_period_resolved.png'),full_page=True)
    with p.expect_download() as d:p.locator('#export').click()
    d.value.save_as(P/'two_period_example.json');out=json.loads((P/'two_period_example.json').read_text());assert out['synthetic'] and out['certificate']['rows'][2]['status']=='BELOW';checks.append('JSON exact export')
    p.locator('#rows tr').nth(0).locator('input').nth(1).fill('999');assert not p.locator('#qualified').is_checked() and p.locator('#result').is_hidden();p.locator('#run').click();assert 'qualification' in p.locator('#error').inner_text();checks.append('qualification invalidated on edit')
    p.locator('#qualified').check();p.locator('#run').click();assert 'Upper endpoints' in p.locator('#error').inner_text();checks.append('reject inverted interval');p.locator('#example').click();p.locator('#lang').click();assert p.locator('html').get_attribute('dir')=='rtl';checks.append('Arabic display')
    p.set_viewport_size({'width':390,'height':844});p.locator('#example').click();assert p.locator('#result').is_visible();assert p.evaluate('document.documentElement.scrollWidth <= innerWidth');checks.append('mobile responsive')
    p.locator('#add').click();assert p.locator('#rows tr').count()==5 and p.locator('#result').is_hidden();p.locator('#rows tr').last.locator('button').click();assert p.locator('#rows tr').count()==4;checks.append('add/remove candidates');b.close()
assert not errors and not req,(errors,req)
report=dict(status='PASS',html_sha256=hashlib.sha256((P/'two-period.html').read_bytes()).hexdigest(),synthetic_cases=len(cases),group_count_parity=groups,focus_status_parity=focus,exact_endpoint_parity=bound_checks,independent_python_sweep_and_pivot=True,browser_checks=checks,page_errors=errors,external_requests=req,public_http_verified=False)
(P/'TWO_PERIOD_QA.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
