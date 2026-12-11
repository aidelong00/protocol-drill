// mg/dL after a blood sugar is optional, like mmHg (user's rule, Dextrose case). Every mg/dL on the cards and in the
// protocols is a blood sugar.
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,nextWord,displayText,BUILTIN,PROTOS};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++; if(fails<25) console.log('FAIL:',m);} };
const typedOf=a=>M.displayText(a).replace(/[•◦Ⓐ✪⁰¹²³⁴⁵⁶⁷⁸⁹‡†§*]/g,' ').replace(/≥/g,'>=').replace(/≤/g,'<=').replace(/\s+/g,' ').trim();
const items=[]; for(const d of M.BUILTIN) for(const i of d.items) if(typeof i.a==='string') items.push(i);
for(const p of M.PROTOS) for(const a of p.parts.map(x=>x[2]).concat(p.n?[p.n]:[])) items.push({d:p.num+' '+p.t,a,nw:1,ac:1});
let cnt=0;
for(const it of items){ const T=typedOf(it.a); if(!/mg\/dL/i.test(T)) continue;
  for(const mode of ['keys','exact']){ if(!M.gradeItem(it,T,mode).pass) continue; cnt++;
    const none=T.replace(/\s*mg\/dL/gi,''), first=T.replace(/\s*mg\/dL/i,''), spoken=T.replace(/mg\/dL/gi,'milligrams per deciliter'), lower=T.replace(/mg\/dL/gi,'mg/dl');
    for(const [k,t] of [['none',none],['first only',first],['spoken',spoken],['lowercase',lower]]){ const g=M.gradeItem(it,t,mode); ok(g.pass,`${it.d}: mg/dL ${k} (${mode}) ${JSON.stringify(g.missing)}`); }
    const live=t=>{ let ty=''; for(const w of t.split(' ')){ ty+=w+' '; const s=M.liveCheck(it,ty,mode).state; if(s!=='ok') return s; } return 'ok'; };
    if(live(T)==='ok') ok(live(none)==='ok',`${it.d}: no warning without mg/dL (${mode})`);   // (S-144 warns on its "15°" either way)
  } }
ok(cnt>=16,'cards/sections with mg/dL checked: '+cnt);
const dx=M.BUILTIN.find(x=>x.id==='dose').items.find(i=>i.d.startsWith('Dextrose'));
ok(M.gradeItem(dx,"D10 25 grams iv if bs less than 60 mg/dl\nIf pt remains symptomatic and bs remains <60 mg/dl mr",'keys').pass,"the user's answer passes");
ok(M.gradeItem(dx,"D10 25 grams iv if bs less than 60\nIf pt remains symptomatic and bs remains <60 mr",'keys').pass,'without mg/dL passes');
ok(!M.gradeItem(dx,"D10 25 gm IV if BS <60 mg\nIf patient remains symptomatic and BS remains <60, MR",'keys').pass,'"mg" alone is still wrong');
ok(!M.gradeItem(dx,"D10 25 mg IV if BS <60\nIf patient remains symptomatic and BS remains <60, MR",'keys').pass,'"mg" for "gm" still wrong');
ok(!M.gradeItem(dx,"D10 25 gm IV if BS <50\nIf patient remains symptomatic and BS remains <60, MR",'keys').pass,'the number still counts');
// mg elsewhere (doses) is untouched
const ep=M.BUILTIN.find(x=>x.id==='dose').items.find(i=>/mg/.test(M.displayText(i.a))&&!/mg\/dL/.test(M.displayText(i.a)));
const ET=typedOf(ep.a); ok(!M.gradeItem(ep,ET.replace(/ mg\b/,''),'keys').pass,`${ep.d}: leaving out a dose "mg" still fails`);
console.log(fails?`${fails} FAIL of ${n}`:`ALL PASS (${n}; ${cnt} with mg/dL)`); process.exit(fails?1:0);
