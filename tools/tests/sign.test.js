// "≥"/"≤" written without the "or equal to" (">"/"<"): accepted with a note. The other way round still fails.
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,PROTOS,BUILTIN};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++;console.log('FAIL:',m);} };
const P=M.PROTOS;
const txt=(num,t,lvl)=>P.find(p=>p.num===num&&(!t||p.t===t)).parts.find(x=>x[1]===lvl)[2];
// the packet's underlined ">" signs are now ≥
ok(txt('S-126','','BLS').includes('If SBP ≥100 mmHg'),'S-126: SBP ≥100');
ok(txt('S-127','Atrial Fibrillation / Flutter','ALS').includes('Rate ≥180 and unstable'),'A-fib: Rate ≥180');
ok((txt('S-138','','ALS').match(/maintain SBP ≥90/g)||[]).length===2,'S-138: SBP ≥90 twice');
ok(txt('S-163','Adjunct Cardiac Devices','ALS').includes('AICD firing ≥2'),'S-163 adjunct: AICD firing ≥2');
const it={d:'x',a:'• If SBP ≥100 mmHg, may assist patient\n• SBP ≤90 mmHg'};
const g=(t,m)=>M.gradeItem(it,t,m||'keys');
for(const m of ['keys','exact']){
  let r=g('If SBP >=100 mmHg, may assist patient SBP <=90 mmHg',m); ok(r.pass&&!r.signs.length,`${m}: >= typed: pass, no note`);
  r=g('If SBP >100 mmHg, may assist patient SBP <=90 mmHg',m); ok(r.pass&&r.signs.length===1&&r.signs[0].want==='≥100'&&r.signs[0].got==='>100',`${m}: > for ≥: pass with note ${JSON.stringify(r.signs)}`);
  r=g('If SBP greater than 100, may assist patient SBP less than 90',m); ok(r.pass&&r.signs.length===2,`${m}: spoken "greater than"/"less than": pass with 2 notes ${JSON.stringify(r.missing)}`);
  r=g('If SBP greater than or equal to 100, may assist patient SBP less than or equal to 90',m); ok(r.pass&&!r.signs.length,`${m}: spoken "or equal to": pass, no note`);
  r=g('If SBP <100 mmHg, may assist patient SBP <=90 mmHg',m); ok(!r.pass,`${m}: < for ≥ fails`);
  r=g('If SBP >100 mmHg, may assist patient SBP <=80 mmHg',m); ok(!r.pass,`${m}: wrong number still fails`);
}
const it2={d:'x',a:'• If SBP >100 mmHg, may assist patient'};
ok(!M.gradeItem(it2,'If SBP >=100 mmHg, may assist patient','keys').pass,'card >, typed ≥: still fails (adds "or equal to")');
ok(M.liveCheck(it,'If SBP >100 mmHg, may assist patient ','keys').state==='ok','live check: no warning for > in place of ≥');
// a drug card with ≥
const dose=M.BUILTIN.flatMap(d=>d.items).find(i=>typeof i.a==='string'&&/≥\d/.test(i.a));
if(dose){ const T=dose.a.replace(/[•◦Ⓐ✪⁰¹²³⁴⁵⁶⁷⁸⁹‡†§*]/g,' ').replace(/≥/g,'>').replace(/≤/g,'<=').replace(/\s+/g,' ').trim(); const r=M.gradeItem(dose,T,'keys'); ok(r.pass&&r.signs.length>0,'drug card '+dose.d+': > for ≥ passes with a note '+JSON.stringify(r.missing)); }
console.log(fails?`${fails}/${n} FAILED`:`ALL PASS (${n})`);
