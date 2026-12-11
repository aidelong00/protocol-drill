// Dose boxes: the drug's own name may be left out, or added, since it's obviously that drug (user's rule, 2026-12-10).
// Its concentration (1:10,000, D10) and any other drug in the box still count.
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,nextWord,displayText,refOf,optsOf,inSeq,BUILTIN};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++; if(fails<30) console.log('FAIL:',m);} };
const typedOf=a=>M.displayText(a).replace(/[•◦]/g,' ').replace(/≥/g,'>=').replace(/≤/g,'<=').replace(/\s+/g,' ').trim();
const live=(it,t,mode)=>{ let ty=''; for(const w of t.split(' ')){ ty+=w+' '; const s=M.liveCheck(it,ty,mode).state; if(s!=='ok') return s; } return 'ok'; };
let cnt=0;
for(const id of ['dose','peds']) for(const it of M.BUILTIN.find(x=>x.id===id).items){ if(it.na) continue;
  const T=typedOf(it.a), dn=M.optsOf(it).dn;
  // drop every whole-name occurrence of the card's own drug, as typed words
  const names=[]; for(const q of dn) names.push(q);
  const words=T.split(' '); const keep=[];
  const nt=w=>{ const r=M.refOf(w.replace(/[,.:;]+$/,'')); return r.toks.map(x=>x.t); };
  let dropped=0;
  for(let i=0;i<words.length;i++){
    let hit=0; for(const q of dn){ const span=[]; let k=i, toks=[]; while(k<words.length&&toks.length<q.length){ toks=toks.concat(nt(words[k])); k++; } if(toks.length===q.length&&q.every((t,j)=>t===toks[j])){ hit=k-i; break; } }
    if(hit){ const last=words[i+hit-1]; const tail=(last.match(/[,.:;]+$/)||[''])[0]; if(tail&&keep.length) keep[keep.length-1]+=tail; i+=hit-1; dropped++; continue; }
    keep.push(words[i]);
  }
  const without=keep.join(' ').replace(/\(\s*\)/g,'').replace(/\s+/g,' ').trim();
  for(const mode of ['keys','exact']){ if(!M.gradeItem(it,T,mode).pass) continue;
    if(dropped){ cnt++; const g=M.gradeItem(it,without,mode); ok(g.pass,`${id} ${it.d}: without the drug name (${mode}) ${JSON.stringify(g.missing)} | ${without.slice(0,120)}`);
      if(live(it,T,mode)==='ok') ok(live(it,without,mode)==='ok',`${id} ${it.d}: no warning without the name (${mode})`); }
    const first=dn[0].join(' ');
    const g2=M.gradeItem(it,first+' '+T,mode); ok(g2.pass,`${id} ${it.d}: drug name added at the start (${mode}) ${JSON.stringify(g2.missing)}`);
  } }
ok(cnt>=60,'boxes checked: '+cnt);
const card=(d,name)=>M.BUILTIN.find(x=>x.id===d).items.find(i=>i.d===name);
const P=(it,t,mode='keys')=>M.gradeItem(it,t,mode);
ok(P(card('dose','Adenosine'),'6 mg rapid IV/IO followed by 20 mL NS rapid IV/IO\nIf no conversion, 12 mg rapid IV/IO followed by 20 mL NS rapid IV/IO, MR x1').pass,'Adenosine without its name');
ok(P(card('dose','Adenosine'),'Adenosin 6 mg rapid IV/IO followed by 20 mL NS rapid IV/IO\nIf no conversion, adenosine 12 mg rapid IV/IO followed by 20 mL NS rapid IV/IO, MR x1').pass,'a typo in the drug name is fine');
ok(P(card('dose','Diphenhydramine'),'50 mg IV/IM').pass,'Diphenhydramine "50 mg IV/IM"');
ok(P(card('dose','Fentanyl'),'IV: Fentanyl up to 100 mcg IV. MR up to 50 mcg IV q5 min x2. Maximum total dose 200 mcg IV. IN: up to 50 mcg IN. MR up to 50 mcg IN q15 min x2. Maximum total dose 150 mcg IN').pass,'Fentanyl named where the box doesn\'t');
const e10=card('dose','Epinephrine (1:10,000)');
ok(P(e10,'For cardiac arrest, 1:10,000 1 mg IV/IO q3-5 min. For VF and pulseless VT, 1:10,000 1 mg IV/IO q3-5 min, begin after second defibrillation. For cardiac arrest with hypothermia, 1:10,000 1 mg IV/IO x1').pass,'Epinephrine name left out, concentration kept');
ok(!P(e10,'For cardiac arrest, epinephrine 1 mg IV/IO q3-5 min. For VF and pulseless VT, epinephrine 1 mg IV/IO q3-5 min, begin after second defibrillation. For cardiac arrest with hypothermia, epinephrine 1 mg IV/IO x1').pass,'the concentration still counts');
const dx=card('dose','Dextrose'); ok(!P(dx,'25 gm IV if BS <60 mg/dL. If patient remains symptomatic and BS remains <60 mg/dL, MR').pass,'D10 still counts');
const cc=card('dose','Calcium Chloride'); const CC=typedOf(cc.a);
ok(P(cc,CC.replace(/CaCl2 /g,'')).pass,'Calcium Chloride without CaCl2');
ok(!P(cc,CC.replace('calcium channel blocker','channel blocker')).pass,'"calcium" of "calcium channel blocker" still counts');
const ip=card('dose','Ipratropium Bromide'); ok(!P(ip,'Ipratropium bromide 2.5 mL 0.02% via nebulizer added to first dose of albuterol').pass,'another drug in the box (levalbuterol) still counts');
ok(P(ip,'2.5 mL 0.02% via nebulizer added to first dose of albuterol/levalbuterol').pass,'Ipratropium bromide left out');
ok(!P(card('dose','Aspirin'),'Ibuprofen 324 mg chewable PO').pass,'a different drug is still wrong');
// not on other decks
const ind=M.BUILTIN.find(x=>x.id==='ind').items.find(i=>i.d==='Aspirin');
ok(!M.optsOf(ind).dn,'only dose boxes');
console.log(fails?`${fails} FAIL of ${n}`:`ALL PASS (${n}; ${cnt} boxes)`); process.exit(fails?1:0);
