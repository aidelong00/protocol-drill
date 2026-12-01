"""Opening a deck or protocol and backing out without typing doesn't leave it "In progress 0/x"."""
import json
from playwright.sync_api import sync_playwright
def ok(c,m): print(('PASS ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':1000}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('file:///home/claude/protocol-drill/index.html'); pg.wait_for_timeout(200)
    pg.evaluate("()=>{ localStorage.clear(); localStorage.setItem('pdrill:v1',JSON.stringify({settings:{mode:'keys',auto:false,v:3,live:false,prot:true},progress:{},custom:[],mnem:{},mnemLast:{},updatedAt:Date.now()})); }")
    pg.reload(); pg.wait_for_timeout(250)
    runs=lambda: pg.evaluate("JSON.parse(localStorage.getItem('pdrill:v1')).runs||{}")
    row=lambda sel: pg.inner_text(sel).replace('\n',' ')
    # medication deck: open, back
    pg.click('[data-act=drugs]'); pg.wait_for_timeout(100)
    pg.click('[data-act=start][data-id=moa]'); pg.wait_for_timeout(200)
    pg.click('.back'); pg.wait_for_timeout(150)
    r=runs().get('moa'); ok(not r or r.get('gone'),'moa: nothing saved after open + back')
    t=row('[data-act=start][data-id=moa]'); ok('In progress' not in t and 'Not started' in t,'moa row: Not started, no In progress: '+t)
    # open, type something, back -> in progress
    pg.click('[data-act=start][data-id=moa]'); pg.wait_for_timeout(200)
    pg.click('#ans'); pg.keyboard.type('blocks '); pg.wait_for_timeout(200)
    pg.click('.back'); pg.wait_for_timeout(150)
    t=row('[data-act=start][data-id=moa]'); ok('In progress' in t,'typed something: In progress shows: '+t)
    # typed then erased everything -> dropped on back
    pg.click('[data-act=start][data-id=moa]'); pg.wait_for_timeout(200)
    ok(pg.input_value('#ans').strip()=='blocks','draft came back')
    pg.fill('#ans',''); pg.dispatch_event('#ans','input'); pg.wait_for_timeout(150)
    pg.click('.back'); pg.wait_for_timeout(150)
    t=row('[data-act=start][data-id=moa]'); ok('In progress' not in t,'erased then back: no In progress: '+t)
    r=runs().get('moa'); ok(not r or r.get('gone'),'erased then back: run dropped')
    # a missed answer stays in progress
    pg.click('[data-act=start][data-id=moa]'); pg.wait_for_timeout(200)
    pg.fill('#ans','wrong answer'); pg.dispatch_event('#ans','input'); pg.keyboard.press('Enter'); pg.wait_for_timeout(250)
    pg.click('.back'); pg.wait_for_timeout(150)
    t=row('[data-act=start][data-id=moa]'); ok('In progress' in t,'after a miss: In progress shows: '+t)
    # Review page button
    pg.click('[data-act=study][data-id=class]'); pg.wait_for_timeout(150)
    ok('Start drill' in pg.inner_text('.actions'),'review: Start drill for an untouched deck')
    pg.click('.back'); pg.wait_for_timeout(150)
    # protocol card: open, back
    pg.click('.back'); pg.wait_for_timeout(100); pg.click('[data-act=protos]'); pg.wait_for_timeout(100)
    pg.click('[data-act=plist][data-grp=a]'); pg.wait_for_timeout(100)
    pg.click('#protoList [data-act=start]'); pg.wait_for_timeout(200)
    pid=pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('pdrill:v1')).runs||{}).filter(k=>k.startsWith('proto:'))")
    ok(pid==[],'protocol: nothing saved just by opening')
    pg.click('.back'); pg.wait_for_timeout(150)
    t=pg.inner_text('#protoList .row'); ok('In progress' not in t,'protocol row: no In progress: '+t.replace('\n',' '))
    # BLS deck: open, back
    pg.click('.back'); pg.wait_for_timeout(100)
    pg.click('[data-act=start][data-id=pbls-a]'); pg.wait_for_timeout(200); pg.click('.back'); pg.wait_for_timeout(150)
    t=row('[data-act=start][data-id=pbls-a]'); ok('In progress' not in t,'BLS deck row: no In progress: '+t)
    # reload mid-drill with nothing typed: comes back fresh, not in progress
    pg.click('[data-act=start][data-id=pals-a]'); pg.wait_for_timeout(200)
    pg.reload(); pg.wait_for_timeout(250)
    pg.click('[data-act=protos]'); pg.wait_for_timeout(100)
    t=row('[data-act=start][data-id=pals-a]'); ok('In progress' not in t,'closed the app on an untouched drill: no In progress: '+t)
    ok(not errs,'no page errors '+str(errs[:3]))
    b.close()
