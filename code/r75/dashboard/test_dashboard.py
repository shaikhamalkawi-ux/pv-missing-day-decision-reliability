from pathlib import Path
from playwright.sync_api import sync_playwright
import json, hashlib, csv, random, sys
P=Path(__file__).parent
source=(P/'two-period.html').read_text(); errors=[];requests=[];checks=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']); p=b.new_page(viewport={'width':1365,'height':1000},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http://','https://')) else None)
    p.set_content(source,wait_until='load');assert p.locator('#result').is_visible();assert 'SYNTHETIC' in p.locator('#report-source').inner_text();assert p.locator('#output tr').count()==4;checks.append('automatic labeled sample')
    p.locator('#view-results').click(); p.screenshot(path=str(P/'dashboard_initial.png'),full_page=True)
    assert p.evaluate('last.counts.BELOW + last.counts["NOT BELOW"] + last.counts.HOLD + last.counts.UNRESOLVED === last.certificate.rows.length');assert p.locator('.kpi').count()==4 and p.locator('.chart-row').count()==4;checks.append('KPI and chart derived from exact result')
    p.locator('#restore').click(); assert 'C UNRESOLVED → BELOW' in p.locator('#comparison').inner_text();assert p.evaluate('last.comparison.afterFixed >= last.comparison.beforeFixed');checks.append('synthetic before/after and monotone fixed flags')
    p.locator('#sensitivity-details summary').click();assert p.locator('#sensitivity tr').count()==5;checks.append('threshold matrix')
    # Independent comparisons of the new sensitivity display against original exact engine.
    parity=p.evaluate('''()=>{let seed=8265;let rnd=n=>{seed=(1664525*seed+1013904223)>>>0;return seed%n};let k=0;for(let j=0;j<180;j++){let rows=Array.from({length:2+rnd(7)},(_,i)=>{let a=rnd(101),l=rnd(101),u=rnd(3),v=rnd(3);return [String(i),String(a),u===0?'':String(a+(u===1?0:rnd(20))),String(l),v===0?'':String(l+(v===1?0:rnd(20)))]});let c=['90','95','97.5','100'][rnd(4)];let base=analyze(rows,c,'95');for(let s of getSensitivity(base)){let truth=analyze(rows,c,s.reviewThresholdPercent);for(let i=0;i<rows.length;i++){if(s.rows[i].status!==truth.rows[i].status)throw Error('sensitivity mismatch');k++}}}return k}''');checks.append('sensitivity parity against fresh exact solves')
    p.screenshot(path=str(P/'dashboard_restored.png'),full_page=True)
    with p.expect_download() as d:p.locator('#export').click()
    d.value.save_as(P/'report.json');o=json.loads((P/'report.json').read_text());assert o['synthetic'] and o['comparison']['afterStatus']=='BELOW' and len(o['sensitivity'])==4;checks.append('JSON export includes audit trail')
    with p.expect_download() as d:p.locator('#export-csv').click()
    d.value.save_as(P/'results.csv');a=list(csv.DictReader((P/'results.csv').open()));assert len(a)==4 and a[2]['status']=='BELOW' and a[2]['upper_numerator'];checks.append('CSV exact numerator denominator export')
    p.pdf(path=str(P/'dashboard_report.pdf'),format='A4',print_background=True);checks.append('printable report generated')
    with p.expect_download() as d:p.locator('#template').click()
    d.value.save_as(P/'intervals.csv');p.locator('#import-file').set_input_files(P/'intervals.csv');p.wait_for_function('!document.getElementById("qualified").checked');assert not p.locator('#qualified').is_checked() and p.locator('#result').is_hidden();p.locator('#qualified').check();p.locator('#run').click();assert p.locator('#result').is_visible() and p.evaluate('last.synthetic===false');checks.append('CSV import never grants qualification')
    p.locator('#own').click();assert p.locator('#rows tr').count()==2 and p.locator('#result').is_hidden();checks.append('clear sample for own data')
    # Invalid file should not silently replace valid data; malicious ID rendered as text, never HTML.
    (P/'bad.csv').write_text('a,b,c\n1,2,3\n');p.locator('#import-file').set_input_files(P/'bad.csv');p.wait_for_function('document.getElementById("error").textContent.includes("headers")');assert p.locator('#rows tr').count()==2;checks.append('reject invalid CSV schema')
    (P/'quoted.csv').write_text('array,reference_lower,reference_upper,evaluation_lower,evaluation_upper\n"=danger, quoted",100,100,95,95\n"B""test",100,100,100,100\n');p.locator('#import-file').set_input_files(P/'quoted.csv');p.wait_for_function('document.querySelector("#rows input").value === "=danger, quoted"');p.locator('#qualified').check();p.locator('#run').click();assert p.locator('#output tr').first.locator('td').first.inner_text()=='=danger, quoted';
    with p.expect_download() as d:p.locator('#export-csv').click()
    d.value.save_as(P/'safe.csv');assert list(csv.DictReader((P/'safe.csv').open()))[0]['array'].startswith("'=danger");checks.append('quoted CSV and spreadsheet formula guard')
    p.locator('#example').click();p.locator('#lang').click();assert p.locator('html').get_attribute('dir')=='rtl';p.set_viewport_size({'width':390,'height':844});p.locator('#view-results').click();assert p.evaluate('document.documentElement.scrollWidth <= innerWidth');p.screenshot(path=str(P/'dashboard_mobile_ar.png'),full_page=True);checks.append('Arabic mobile layout without horizontal page overflow')
    b.close()
assert not errors and not requests,(errors,requests)
report={'status':'PASS','html_sha256':hashlib.sha256((P/'two-period.html').read_bytes()).hexdigest(),'dashboard_checks':checks,'threshold_status_parity':parity,'page_errors':errors,'external_requests':requests,'scope':'UI, synthetic input and exact arithmetic parity only; not field validation'}
(P/'DASHBOARD_QA.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
