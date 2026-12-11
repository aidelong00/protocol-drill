"""Drugs / Treatment Protocols tabs, protocol cards, BLS/ALS decks, Acronym button."""
import json, re
from playwright.sync_api import sync_playwright
def ok(c,m): print(('PASS ' if c else 'FAIL ')+m)
html=open('/home/claude/protocol-drill/index.html').read()
PROTOS=json.loads(html.split('const PROTOS=')[1].split(';\n')[0])
def acro(t):
    out=[]
    for l in t.split('\n'):
        s=re.sub(r'^[\s•◦▪\-–]+','',l); s=re.sub(r'^(?:\d+|[a-z])\.\s+','',s); s=re.sub(r'^[*‡†§✪Ⓐ⁰¹²³⁴-⁹\s]+','',s)
        m=re.match(r'^[<>≤≥]?\d+(?:[.,]\d+)*',s)
        if m: out.append(m.group(0)); continue
        c=re.search(r'[A-Za-z0-9]',s)
        if c: out.append(c.group(0).upper())
    return out
def plain(a): return re.sub(r'\s+',' ',re.sub(r'[•◦Ⓐ✪⁰¹²³⁴⁵⁶⁷⁸⁹‡†§*]',' ',a).replace('≥','>=').replace('≤','<=')).strip()
S121=next(p for p in PROTOS if p['num']=='S-121')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':1100},device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('file:///home/claude/protocol-drill/index.html'); pg.wait_for_timeout(200)
    pg.evaluate("()=>{ localStorage.clear(); localStorage.setItem('pdrill:v1',JSON.stringify({settings:{mode:'keys',auto:false,v:3,live:false,prot:true},progress:{},custom:[],mnem:{},mnemLast:{},updatedAt:Date.now()})); }")
    pg.reload(); pg.wait_for_timeout(250)
    # home
    titles=[e.inner_text() for e in pg.query_selector_all('.tab-row .row-title')]
    ok(titles[:2]==['Drugs','Treatment Protocols'],'home has the Drugs and Treatment Protocols tabs: '+str(titles))
    ok('Medication list' not in pg.inner_text('#app') and pg.query_selector('.set-card') is not None,'medication decks moved off home; settings still there')
    pg.screenshot(path='/home/claude/tests/home2.png',full_page=True)
    # Drugs
    pg.click('[data-act=drugs]'); pg.wait_for_timeout(150)
    ok(pg.inner_text('h1').lower()=='drugs','Drugs screen: '+pg.inner_text('h1'))
    ok(pg.query_selector('[data-act=cards]') is not None and len(pg.query_selector_all('[data-act=start]'))==9,'drug cards row + 8 medication decks + Memorize acronyms')
    pg.click('[data-act=cards]'); pg.wait_for_timeout(150)
    ok('Drugs' in pg.inner_text('.back'),'drug card list goes back to Drugs')
    pg.click('[data-act=start][data-id="card:Adenosine"]'); pg.wait_for_timeout(200)
    ok(not pg.is_visible('#acBtn'),'no Acronym on drug cards')
    ok('Drug cards' in pg.inner_text('.back'),'drug card drill back = Drug cards')
    pg.click('.back'); pg.wait_for_timeout(150); pg.click('.back'); pg.wait_for_timeout(150); pg.click('.back'); pg.wait_for_timeout(150)
    ok(pg.query_selector('.tab-row') is not None,'back to home')
    # Treatment Protocols
    pg.click('[data-act=protos]'); pg.wait_for_timeout(150)
    secs=[e.inner_text().title() for e in pg.query_selector_all('h2.sect')]
    ok(secs==['Adult','Pediatric'],'Adult and Pediatric groups: '+str(secs))
    rows=[e.inner_text() for e in pg.query_selector_all('.row-title')]
    ok(rows==['Learn a protocol','Learn every BLS protocol','Learn every ALS protocol']*2,'three blocks each: '+str(rows))
    pg.screenshot(path='/home/claude/tests/protos.png',full_page=True)
    pg.click('[data-act=plist][data-grp=a]'); pg.wait_for_timeout(150)
    n=len(pg.query_selector_all('#protoList .row')); ok(n==33,f'33 adult protocols listed ({n})')
    pg.fill('#protoSearch','127'); pg.wait_for_timeout(100)
    n=len(pg.query_selector_all('#protoList .row')); ok(n==11,f'search 127 -> 11 parts ({n})')
    pg.fill('#protoSearch','airway'); pg.wait_for_timeout(100)
    ok(pg.inner_text('#protoList .row-title')=='Airway Obstruction','search by name')
    pg.screenshot(path='/home/claude/tests/plist.png',full_page=True)
    pg.click('#protoList [data-act=start]'); pg.wait_for_timeout(200)
    ok(pg.inner_text('#drug')=='BLS' and 'AIRWAY OBSTRUCTION (S-121)' in pg.inner_text('#ask').upper() and '1 OF 3' in pg.inner_text('#ask').upper(),'protocol card: BLS big, protocol small: '+pg.inner_text('#ask'))
    ok('Adult protocols' in pg.inner_text('.back'),'back = Adult protocols')
    ok(pg.is_visible('#acBtn') and 'counts as a miss' in pg.inner_text('#acBtn'),'Acronym button, counts as a miss')
    pg.click('#acBtn'); pg.wait_for_timeout(100)
    got=[e.inner_text() for e in pg.query_selector_all('.ac-letters span')]
    ok(got==acro(S121['parts'][0][2]),'acronym letters: '+' '.join(got))
    ok('5' in got,'number line shows the number (5 back blows)')
    ok(pg.inner_text('#acBtn')=='Hide acronym','button flips to Hide acronym')
    pg.screenshot(path='/home/claude/tests/acronym.png',full_page=True)
    pg.fill('#ans',plain(S121['parts'][0][2])); pg.dispatch_event('#ans','input'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(pg.inner_text('#missTxt')=='1 missed','right answer after Acronym counts as a miss: '+pg.inner_text('#missTxt'))
    fbt=pg.inner_text('#fb'); ok('acronym' in fbt.lower(),'feedback names the acronym: '+fbt[:120].replace('\n',' | '))
    pg.click('#go'); pg.wait_for_timeout(250)
    if pg.inner_text('#drug')=='BLS':  # drug-card style "type it once more from memory"
        pg.fill('#ans',plain(S121['parts'][0][2])); pg.dispatch_event('#ans','input'); pg.keyboard.press('Enter'); pg.wait_for_timeout(250); pg.click('#go'); pg.wait_for_timeout(250)
    ok(pg.inner_text('#drug')=='ALS','second section is ALS: '+pg.inner_text('#drug'))
    ok('counts as a miss' in pg.inner_text('#acBtn') and not pg.is_visible('#acPanel'),'acronym hidden again on the next section')
    pg.fill('#ans',plain(S121['parts'][1][2])); pg.dispatch_event('#ans','input'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(pg.inner_text('#missTxt')=='1 missed','ALS right, no new miss')
    pg.click('#go'); pg.wait_for_timeout(250)
    ok(pg.inner_text('#drug').upper()=='NOTES','third section is Notes: '+pg.inner_text('#drug'))
    secmap={'BLS':S121['parts'][0][2],'ALS':S121['parts'][1][2],'NOTES':S121['n']}
    for _ in range(8):
        if not pg.query_selector('#drug'): break
        pg.fill('#ans',plain(secmap[pg.inner_text('#drug').upper()])); pg.dispatch_event('#ans','input'); pg.keyboard.press('Enter'); pg.wait_for_timeout(250)
        pg.click('#go'); pg.wait_for_timeout(250)
    ok(pg.query_selector('.stats') is not None,'results screen')
    ok('Restart protocol' in pg.inner_text('#app'),'restart protocol button')
    ok('Adult protocols' in pg.inner_text('.back'),'results back = Adult protocols')
    pg.click('.back'); pg.wait_for_timeout(150)
    ok('Not started' not in pg.inner_text('#protoList'),'list row shows progress')
    # BLS / ALS decks
    pg.click('.back'); pg.wait_for_timeout(150)
    pg.click('[data-act=study][data-id=pbls-a]'); pg.wait_for_timeout(200)
    st=pg.inner_text('#app')
    print(st[:300].replace('\n',' | ')); ok('ADULT BLS PROTOCOLS' in st.upper() and 'Unstable Bradycardia' not in st and 'Airway Obstruction (S-121)' in st,'BLS deck review: no ALS-only protocols')
    ok(st.count('Acronym:')==len(pg.query_selector_all('.study li')),'acronym on every review entry')
    ok('Predelivery (S-133)' in st and 'Neonatal Post-Delivery (S-133)' in st,'S-133 BLS parts listed by stage')
    pg.screenshot(path='/home/claude/tests/blsreview.png',full_page=True)
    pg.click('.back'); pg.wait_for_timeout(150)
    pg.click('[data-act=study][data-id=pals-a]'); pg.wait_for_timeout(200)
    st=pg.inner_text('#app'); ok('Unstable Bradycardia (S-127)' in st and 'Ventricular Fibrillation / Pulseless VT (S-127)' in st,'ALS deck has the S-127 parts')
    pg.click('[data-act=start][data-id=pals-a]'); pg.wait_for_timeout(200)
    ok(pg.inner_text('#ask').startswith('ALS') or '·' in pg.inner_text('#ask'),'ALS deck drill: ask line = '+pg.inner_text('#ask'))
    ok(re.match(r'S-1\d\d',pg.inner_text('#sub') or '') is not None,'protocol number under the name: '+pg.inner_text('#sub'))
    ok('Treatment Protocols' in pg.inner_text('.back'),'BLS/ALS deck back = Treatment Protocols')
    ok(pg.is_visible('#acBtn'),'Acronym on the ALS deck')
    pg.screenshot(path='/home/claude/tests/alsdrill.png',full_page=True)
    # pediatric list
    pg.click('.back'); pg.wait_for_timeout(150)
    pg.click('[data-act=plist][data-grp=p]'); pg.wait_for_timeout(150)
    n=len(pg.query_selector_all('#protoList .row')); ok(n==25,f'25 pediatric protocols ({n})')
    ok(pg.inner_text('h1').lower()=='learn a pediatric protocol','pediatric list title')
    # about
    pg.click('.back'); pg.wait_for_timeout(100); pg.click('.back'); pg.wait_for_timeout(100); pg.click('[data-act=about]'); pg.wait_for_timeout(100)
    ok('Acronym' in pg.inner_text('#app') and 'S-160 to S-178' in pg.inner_text('#app'),'About explains protocols and Acronym')
    ok(not errs,'no page errors '+str(errs[:3]))
    b.close()
