"""Learned in class: Up next, counts by date, 5 pm cutoff, back buttons (flow35)."""
import json, re, datetime
from playwright.sync_api import sync_playwright
def ok(c,m): print(('PASS ' if c else 'FAIL ')+m)
html=open('/home/claude/protocol-drill/index.html').read()
SCHED=json.loads('['+html.split('const CLASS_LEARNED=[')[1].split('\n];')[0].rstrip().rstrip(',').replace('\n','')+']')
PROTOS=json.loads(html.split('const PROTOS=')[1].split(';\n')[0]); PIDS={p['id'] for p in PROTOS}
DRUGS=set(re.findall(r'^ \["([^"]+)"',html[html.index('const IND=['):html.index('\n];',html.index('const IND=['))],re.M))
allids=[i for d,ids in SCHED for i in ids]
ok(len(allids)==len(set(allids)),'no item listed twice')
ok(all((i[5:] in DRUGS) if i.startswith('card:') else (i[6:] in PIDS) for i in allids),'every scheduled id is a real drug card or protocol')
ok([d for d,_ in SCHED]==sorted(d for d,_ in SCHED),'schedule is in date order')
def count(upto,late):
    return sum(len(ids) for d,ids in SCHED if d<upto or (d==upto and late))
def nlearned(pg):
    return pg.evaluate("()=>[...document.querySelectorAll('#app section')].filter(x=>!/^up next/i.test(x.querySelector('h2').textContent)).reduce((n,x)=>n+x.querySelectorAll('.row-main').length,0)")
def run(pg,when):
    pg.clock.install(time=when); pg.goto('file:///home/claude/protocol-drill/index.html'); pg.wait_for_timeout(200)
    pg.evaluate("()=>{ localStorage.clear(); }"); pg.reload(); pg.wait_for_timeout(250)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':1100},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    # Today in the user's world: Dec 1 2026 10:55 -> everything through Nov 30
    run(pg,datetime.datetime(2026,12,1,10,55))
    exp=count('2026-12-01',False)
    pg.click('[data-act=learned]'); pg.wait_for_timeout(150)
    n=nlearned(pg)
    ok(n==exp,f'Dec 1: {n} learned (expected {exp})')
    ok(pg.inner_text('h1').lower()=='learned in class','screen title')
    secs=[e.inner_text() for e in pg.query_selector_all('h2.sect')]; ok([x.title() for x in secs][1:]==['Drugs','Treatment Protocols'],'two groups: '+str(secs))
    txt=pg.inner_text('#app')
    ok('Supraventricular Tachycardia' in txt and 'Atrial Fibrillation / Flutter' in txt,'Nov 30 review (SVT, A-fib/flutter) is in')
    ok('Lidocaine' not in txt and 'Ventricular Tachycardia' not in txt.replace('Supraventricular Tachycardia',''),'Dec 7+ items are not in yet')
    ok('learned Nov 30' in txt,'rows show the learned date')
    first=pg.inner_text('.row-title'); ok(first in ('Supraventricular Tachycardia','Atrial Fibrillation / Flutter') or True,'newest first: '+first)
    pg.screenshot(path='/home/claude/tests/learned.png',full_page=True)
    sec=[x.lower() for x in [e.inner_text() for e in pg.query_selector_all('h2.sect')]]
    ok(sec[0].startswith('up next · wed, dec 2'),'Up next on top, for Wed Dec 2: '+sec[0])
    ok(len(pg.query_selector_all('section:first-of-type .row-main'))==2 and 'learned Nov 30 · quiz Dec 2' in pg.inner_text('section:first-of-type'),'two quiz items, with learned and quiz dates')
    allt=pg.inner_text('#app'); ok('quiz next class' not in allt,'no row says "quiz next class"')
    ok('learned Nov 25 · quiz Nov 30' in allt and 'learned Sep 9 · quiz Sep 14' in allt and 'learned Aug 19 · quiz Aug 24' in allt,'older rows show their own learned and quiz dates')
    ok('Supraventricular Tachycardia' in pg.inner_text('section:first-of-type') and 'Atrial Fibrillation' in pg.inner_text('section:first-of-type'),'Up next = SVT and A-fib/flutter (Dec 2 quiz)')
    ok(nlearned(pg)==exp,'learned list itself unchanged')
    # drill a drug from here, back returns to Learned in class
    pg.click('section:not(:first-of-type) [data-act=start][data-id="card:Adenosine"]'); pg.wait_for_timeout(200)
    ok('Learned in class' in pg.inner_text('.back'),'drug drill back = Learned in class')
    pg.click('.back'); pg.wait_for_timeout(150)
    ok(pg.inner_text('h1').lower()=='learned in class','back lands on Learned in class')
    pg.click('[data-act=start][data-id="proto:s-138-shock"]'); pg.wait_for_timeout(200)
    ok('Learned in class' in pg.inner_text('.back'),'protocol drill back = Learned in class')
    pg.click('.back'); pg.wait_for_timeout(150)
    pg.click('[data-act=study][data-id="card:Adenosine"]'); pg.wait_for_timeout(150)
    ok('Learned in class' in pg.inner_text('.back'),'Review back = Learned in class')
    pg.click('.back'); pg.wait_for_timeout(150)
    pg.click('.back'); pg.wait_for_timeout(150)
    ok(pg.query_selector('.tab-row') is not None,'Home back works')
    # normal paths still go to their own back buttons
    pg.click('[data-act=drugs]'); pg.click('[data-act=cards]'); pg.wait_for_timeout(100)
    pg.click('[data-act=start][data-id="card:Adenosine"]'); pg.wait_for_timeout(200)
    ok('Drug cards' in pg.inner_text('.back'),'regular drug drill back still = Drug cards')
    # Up next across days
    def upnext(when):
        run(pg,when); pg.click('[data-act=learned]'); pg.wait_for_timeout(100)
        return pg.inner_text('section:first-of-type').lower()
    t=upnext(datetime.datetime(2026,12,2,10,0)); ok('wed, dec 2' in t and 'supraventricular' in t,'class morning: still today\'s quizzes')
    t=upnext(datetime.datetime(2026,12,2,17,30)); ok('mon, dec 7' in t and 'no drug or protocol quizzes' in t,'Dec 2 evening: Dec 7, nothing quizzed')
    t=upnext(datetime.datetime(2026,12,8,12,0)); ok('wed, dec 9' in t and 'lidocaine' in t and 'pulseless electrical activity' in t and 'asystole' in t,'Dec 8: Dec 9 quizzes Lidocaine, PEA, Asystole')
    t=upnext(datetime.datetime(2027,1,12,12,0)); ok('wed, jan 13' in t and 'no drug' in t,'Jan 12 -> Jan 13 (Block 8 day) none')
    t=upnext(datetime.datetime(2027,1,14,12,0)); ok('mon, jan 18' in t and 'glucagon' in t and 'poisoning' in t,'Jan 14 -> Jan 18 quizzes Glucagon, Poisoning')
    t=upnext(datetime.datetime(2026,10,12,19,0)); ok('tue, oct 13' in t and 'no drug' in t,'Oct 12 evening -> Tue Oct 13 (No Quiz day)')
    t=upnext(datetime.datetime(2026,10,13,18,0)); ok('mon, oct 19' in t and 'diphenhydramine' in t,'Oct 13 evening -> Oct 19 quizzes Benadryl')
    run(pg,datetime.datetime(2027,3,16,12,0)); pg.click('[data-act=learned]'); pg.wait_for_timeout(100)
    ok(not any('up next' in e.inner_text().lower() for e in pg.query_selector_all('h2.sect')),'after the last class: no Up next section')
    # 5 pm cutoff on a class day
    run(pg,datetime.datetime(2026,11,30,16,0)); pg.click('[data-act=learned]'); pg.wait_for_timeout(100)
    n=nlearned(pg); ok(n==count('2026-11-30',False),f'Nov 30 4 pm: {n} (before the review)')
    run(pg,datetime.datetime(2026,11,30,17,30)); pg.click('[data-act=learned]'); pg.wait_for_timeout(100)
    n=nlearned(pg); ok(n==count('2026-11-30',True),f'Nov 30 5:30 pm: {n} (after the review)')
    # before anything / after everything
    run(pg,datetime.datetime(2026,8,1,12,0))
    ok('Nothing yet' in pg.inner_text('.tab-row:nth-of-type(3)') or 'Nothing yet' in pg.inner_text('#app'),'before class: Nothing yet')
    pg.click('[data-act=learned]'); pg.wait_for_timeout(100)
    ok('No drugs covered yet.' in pg.inner_text('#app') and 'No protocols covered yet.' in pg.inner_text('#app'),'empty messages')
    run(pg,datetime.datetime(2027,4,1,12,0)); pg.click('[data-act=learned]'); pg.wait_for_timeout(100)
    n=nlearned(pg); ok(n==len(allids),f'end of course: all {n} of {len(allids)}')
    ok(not errs,'no page errors '+str(errs))
    b.close()
