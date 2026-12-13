from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
from fractions import Fraction as F
from uncertain_plan import plan_batch
from scalar_query import Model,dom,status,new
P=Path(__file__).parent; results={}; errors=[];requests=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);c=b.new_context(accept_downloads=True,offline=True,viewport={'width':1366,'height':920});page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None);page.set_content((P/'index.html').read_text());page.wait_for_selector('#inputs tr');assert page.locator('#inputs tr').count()==6;assert not errors,errors
 page.screenshot(path=str(P/'app_preview.png'),full_page=False)
 page.locator('#gate').check();page.locator('#quickReview').click();page.wait_for_function("() => document.getElementById('batchProgress').textContent==='All system reviews completed.'");print('batch',page.locator('#batchResult').inner_text()[:160]);results['initial_example_rows']=6
 for file,n in [('PV_Example.xlsx',6),('PV_Recovery_Example.xlsx',3),('PV_Query_Example.xlsx',3),('PV_Example.csv',6),('PV_Blank_Template.xlsx',2)]:
  page.locator('#file').set_input_files(str(P/file));page.wait_for_function("() => !document.getElementById('file').disabled && !document.getElementById('file').value");msg=page.locator('#message').inner_text();print(file,msg);assert 'INPUT ERROR' not in msg,msg;assert page.locator('#inputs tr').count()==n;assert not page.locator('#gate').is_checked();
 results['import_roundtrips']=5
 for id,name in [('xlsxSix','PV_Example.xlsx'),('xlsxRecovery','PV_Recovery_Example.xlsx'),('xlsxQuery','PV_Query_Example.xlsx'),('xlsxBlank','PV_Blank_Template.xlsx')]:
  with page.expect_download() as dl:page.locator('#'+id).click()
  d=dl.value;assert d.suggested_filename==name;assert Path(d.path()).read_bytes()==(P/name).read_bytes()
 results['excel_downloads']=4
 page.locator('#nist').click();page.locator('#gate').check();checks=0
 for radius in ['0','1','2.5','3']:
  page.locator('#errorRadius').fill(radius);page.locator('#newPlan').click();page.wait_for_function("() => !document.getElementById('newPlanExport').disabled",timeout=20000)
  record=page.evaluate('latestPlan');expected=plan_batch(record['baseline'],F(radius),2)
  assert record['plan']==expected,(radius,record['plan']['budget_summary'],expected['budget_summary']);checks+=len(expected['actions']);print('radius',radius,expected['budget_summary'][-1]['optimal_guaranteed_new_binary_count'])
 results['bounded_plan_action_parity']=checks
 with page.expect_download() as dl:page.locator('#newPlanExport').click()
 dl.value.save_as(str(P/'synthetic_browser_plan.json'))
 page.screenshot(path=str(P/'plan_preview.png'),full_page=False)
 page.locator('#loadQuery').click();assert page.locator('#newPlanExport').is_disabled();page.locator('#gate').check();page.locator('#queryRun').click();q=page.evaluate('q100export(latestQuery)');print('query',q);assert q['query']['threshold_kWh']==['95','1'] and q['query']['strict'] and q['query']['guaranteed_count']==2 and q['query']['always_resolved']==['C'];results['query_example']='PASS'
 page.locator('#queryPanel details summary').click();page.locator('#boundValue').fill('95');page.locator('#boundRun').click();assert 'additional decisions' in page.locator('#boundResult').inner_text();results['one_sided_preview']='PASS'
 page.locator('#counterPanel summary').click();page.locator('#counterRun').click();assert '19799/1000, 20201/1000' in page.locator('#counterResult').inner_text();results['counter_bounds']='PASS'
 page.locator('#gate').uncheck();page.locator('#queryRun').click();assert 'CHECK INPUT' in page.locator('#queryResult').inner_text();assert page.locator('#queryExport').is_disabled();results['gate_and_stale_results']='PASS'
 # Finite random synthetic cases, compare exact status sets and optimal score against Python kernel.
 import random
 rng=random.Random(2301);qchecks=0
 for k in range(80):
  n=rng.randrange(2,6);x=tuple(rng.randrange(0,31) for _ in range(n));y=tuple(rng.randrange(0,31) for _ in range(n));j=rng.randrange(n);A=rng.randrange(0,15)
  rows=[[str(i),'1',str(A if i==j else x[i]),'' if i==j else str(x[i]),str(y[i]),str(y[i])] for i in range(n)]
  ans=page.evaluate('(rows)=>q100export(q100model(rows))',rows)
  m=Model(x,y,j);base=status(m.get(dom(F(A))));bb=m.choose(F(A),base)
  mapping={0:'UNRESOLVED',1:'BELOW',2:'NOT_BELOW',4:'HOLD'};assert ans['initial']==[mapping[z] for z in base]
  if bb is None:assert ans['query'] is None or ans['query']['guaranteed_count']==ans['query']['possible_count']==0
  else:assert ans['query'] and (ans['query']['guaranteed_count'],ans['query']['possible_count'])==(-bb[0][0],-bb[0][1]),(rows,ans,bb)
  qchecks+=1
 results['scalar_kernel_random_parity']=qchecks
 page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None);page.set_viewport_size({'width':390,'height':844});page.set_content((P/'index.html').read_text());assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');page.screenshot(path=str(P/'mobile_preview.png'),full_page=False);results['mobile_no_page_overflow']='PASS'
 assert not errors,errors;assert not requests,requests;results['network_requests']=len(requests);results['javascript_errors']=len(errors);b.close()
results['status']='PASS';(P/'BROWSER_QA.json').write_text(json.dumps(results,indent=2)+'\n');print(results)
