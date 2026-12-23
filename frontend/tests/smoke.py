import csv, io, json, os, re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None, headless=True)
    page=browser.new_page(accept_downloads=True)
    errors=[]
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://localhost:5173', wait_until='domcontentloaded')
    expect(page.get_by_text('DEMO TELEMETRY')).to_be_visible()
    page.get_by_role('link',name='View Dashboard').click()
    expect(page.get_by_role('heading',name='M-048')).to_be_visible(timeout=30000)
    with page.expect_download() as d:
        page.get_by_role('button',name='Download Fleet Report (CSV)').click()
    data=list(csv.reader(io.StringIO(Path(d.value.path()).read_text())))
    assert len(data)==49, len(data)
    print('PASS Dashboard, 48 machine cards and 48 CSV data rows')
    page.get_by_role('link',name='View Details',exact=False).first.click()
    expect(page.get_by_text('Simulating telemetry for:',exact=False)).to_be_visible()
    page.get_by_role('button',name='Run Failure Diagnostic').click()
    expect(page.get_by_text(re.compile(r'CRITICAL\s+STATUS'))).to_be_visible(timeout=30000)
    expect(page.get_by_text('Uncalibrated model failure score')).to_be_visible()
    with page.expect_download() as d:
        page.get_by_role('button',name='Download Diagnostic Report').click()
    diagnostic=json.loads(Path(d.value.path()).read_text()); assert diagnostic['demo_mode'] and diagnostic['risk_level']=='CRITICAL' and diagnostic['estimated_failure_hours'] is None
    page.get_by_role('button',name='Normal Operating Sample').click()
    page.get_by_role('button',name='Run Failure Diagnostic').click()
    expect(page.get_by_text(re.compile(r'HEALTHY\s+STATUS'))).to_be_visible(timeout=30000)
    expect(page.get_by_text('No configured sensor threshold was flagged.')).to_be_visible()
    assert not page.get_by_text('This sensor reading is outside the expected operating envelope.').count()
    print('PASS Critical/normal predictions, report JSON and healthy explanation')
    page.get_by_role('link',name='Anomaly Log').click()
    expect(page.get_by_text('52 simulated anomaly events',exact=False)).to_be_visible(timeout=30000)
    page.get_by_role('combobox').select_option('CRITICAL')
    expect(page.get_by_text('10 simulated anomaly events',exact=False)).to_be_visible()
    assert page.locator('tbody tr').count()==10
    first=page.locator('tbody tr').first.locator('td').nth(1).inner_text()
    page.get_by_role('textbox',name='Search Machine or Sensor...').fill(first)
    with page.expect_download() as d1:
        page.get_by_role('button',name='Download CSV').click()
    result=list(csv.reader(io.StringIO(Path(d1.value.path()).read_text())))
    assert len(result)==2 and result[1][1]==first and result[1][4]=='CRITICAL',result
    print('PASS Anomaly severity, search, filtered CSV')
    assert not errors, errors
    browser.close()
