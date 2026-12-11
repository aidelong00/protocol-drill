# Memorize acronyms: a subsection of Adverse effects on the Drugs tab; letters follow the view last used per drug.
import json, re
from playwright.sync_api import sync_playwright
def ok(c,m): print(('PASS ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':1000},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('file:///home/claude/protocol-drill/index.html'); pg.wait_for_timeout(200)
    pg.evaluate("()=>{ localStorage.clear(); localStorage.setItem('pdrill:v1',JSON.stringify({settings:{mode:'keys',auto:false,v:3,live:false,prot:true,mnemView:'az'},progress:{},custom:[],mnem:{Aspirin:'Nice Elephants Grin'},mnemLast:{Adenosine:'az',Aspirin:'mine'},updatedAt:Date.now()})); }")
    pg.reload(); pg.wait_for_timeout(200)
    st=lambda: pg.evaluate("JSON.parse(localStorage.getItem('pdrill:v1'))")
    pg.click('[data-act=drugs]'); pg.wait_for_timeout(150)
    titles=[e.inner_text() for e in pg.query_selector_all('.row-title')]
    i=titles.index('Learn every adverse effect') if 'Learn every adverse effect' in titles else -1
    ok(i>=0 and i+1<len(titles) and titles[i+1]=='Memorize acronyms','Memorize acronyms sits right under Adverse effects')
    sub=pg.query_selector('.row.row-sub'); ok(sub is not None and 'Memorize acronyms' in sub.inner_text() and '25 drugs' in sub.inner_text(),'it is shown as a subsection row: '+(sub.inner_text().replace('\n',' | ') if sub else ''))
    el=pg.query_selector('.row.row-sub'); el.scroll_into_view_if_needed(); bb=el.bounding_box()
    pg.screenshot(path='/home/claude/tests/acr_drugs.png',clip={'x':0,'y':max(0,bb['y']-160),'width':390,'height':300})
    # Review: letters per drug in the view last used (Adenosine A-Z, Aspirin own mnemonic, others book order)
    sub.query_selector('[data-act=study]').click(); pg.wait_for_timeout(200)
    def entry(name):
        for li in pg.query_selector_all('.study li'):
            if li.query_selector('.q').inner_text()==name: return li
    ad=entry('Adenosine'); asp=entry('Aspirin'); amio=entry('Amiodarone')
    ok(ad and ad.query_selector('.a').inner_text().strip()=='D F F H N P S S','Adenosine in A-Z: '+(ad.query_selector('.a').inner_text() if ad else '?'))
    ok(asp and asp.query_selector('.a').inner_text().strip()=='N E G','Aspirin in the order of the mnemonic: '+(asp.query_selector('.a').inner_text() if asp else '?'))
    ok(amio and amio.query_selector('.a').inner_text().strip()=='H W P B A D N B','Amiodarone in book order (never switched; the global A-Z setting does not apply): '+(amio.query_selector('.a').inner_text() if amio else '?'))
    ok(ad.inner_text().count('Dizziness · Feeling of impending doom · Flushing')==1,'the key (effects in that order) is under the letters, once')
    ok('Get these down' in pg.inner_text('.lede'),'Review intro: '+pg.inner_text('.lede')[:90])
    # Drill just Adenosine
    ad.query_selector('[data-act=drillone]').click(); pg.wait_for_timeout(200)
    ok('A–Z' in pg.inner_text('#cardHint') and 'ACRONYM' in pg.inner_text('#ask').upper(),'card says which order: '+pg.inner_text('#cardHint'))
    ok(pg.get_attribute('#ans','placeholder')=='Type the letters','placeholder')
    ok(not pg.is_visible('#mnBtn'),'no Show mnemonic button (it would give the answer away)')
    pg.screenshot(path='/home/claude/tests/acr_card.png',clip={'x':0,'y':0,'width':390,'height':760})
    pg.click('#nwBtn'); pg.wait_for_timeout(150); ok('D' in pg.inner_text('#app'),'Show next word gives the first letter')
    pg.fill('#ans','dffhnpss'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    print('after check:',pg.inner_text('.fb')[:200].replace('\n',' | '))
    ok(pg.query_selector('.fb.ok,.fb.redo') is not None and pg.inner_text('.fb').count('Dizziness')==1,'right letters pass, and the key shows once')
    # Full deck: a wrong answer, then retype
    pg.goto('file:///home/claude/protocol-drill/index.html'); pg.wait_for_timeout(200)
    pg.click('[data-act=drugs]'); pg.wait_for_timeout(150); pg.click('.row.row-sub [data-act=start]'); pg.wait_for_timeout(200)
    name=pg.inner_text('#drug'); print('first card:',name)
    pg.fill('#ans','QQQ'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    fb=pg.inner_text('.fb'); print('miss:',fb[:220].replace('\n',' | '))
    if ' · ' in fb: ok(fb.count(fb.split(' · ')[1])==1,'the key shows once on a miss')   # (a drug with one effect has no " · ")
    ok('1 mistake: retype the whole answer' in fb.lower() and 'letter 1' in fb and 'extra' in fb,'a wrong answer: retype the whole thing, letters named')
    pg.screenshot(path='/home/claude/tests/acr_miss.png',clip={'x':0,'y':0,'width':390,'height':900})
    want=pg.inner_text('.fb-ans').strip(); pg.fill('#ans',want.replace(' ','')); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    s1=st()['runs'].get('acr'); ok(s1 and s1['phase']!='retype','retyping the letters moves on')
    # switching the view for this drug doesn't restart the run
    pg.evaluate("n=>{ const s=JSON.parse(localStorage.getItem('pdrill:v1')); s.mnemLast[n]='az'; s.updatedAt=Date.now(); localStorage.setItem('pdrill:v1',JSON.stringify(s)); }",name)
    pg.reload(); pg.wait_for_timeout(200); pg.click('[data-act=drugs]'); pg.wait_for_timeout(150)
    ok('In progress' in pg.inner_text('.row.row-sub') or 'Resume' in pg.inner_text('.row.row-sub') or '1/' in pg.inner_text('.row.row-sub') ,'run kept after switching a view: '+pg.inner_text('.row.row-sub').replace('\n',' | '))
    ok(not errs,'no page errors '+str(errs[:2]))
    b.close()
