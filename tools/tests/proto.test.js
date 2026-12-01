// Treatment protocols: data shape, acronym rules, and every section graded against its own text.
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,nextWord,displayText,acronymOf,PROTOS};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++;console.log('FAIL:',m);} };

// --- acronym
const A=t=>M.acronymOf(t).join(' ');
ok(A('• 100% O2 via mask')==='100','100% O2 -> 100: '+A('• 100% O2 via mask'));
ok(A('For conscious patient\n• Reassure, encourage coughing\n• O2 PRN')==='F R O','heading + bullets');
ok(A('• 5 back blows (slaps), followed by 5 abdominal thrusts')==='5','5 back blows');
ok(A('1. Remove 1 mL normal saline\n2. Add 1 mL of epinephrine')==='R A','numbered list markers skipped');
ok(A('‡SBP <90 mmHg and exhibiting')==='S','footnote mark skipped');
ok(A('¹ These symptoms are often a precursor')==='T','superscript footnote skipped');
ok(A('  • Unstable bradycardia\nOR\nthen')==='U O T','nested bullet, OR, then');
ok(A('• 0.5 mg IM')==='0.5','decimal number');
ok(A('≥20 weeks gestation')==='≥20','comparison sign kept with number');
ok(A('• 12-lead ECG')==='12','12-lead -> 12');
ok(A('• 250 mL fluid bolus IV/IO, MR Ⓐ')==='250','250 mL');
ok(A('a. If there is a single ambulance\nb. Field personnel')==='I F','lettered list markers skipped');

// --- data
const P=M.PROTOS;
ok(P.length===58,'58 protocols, got '+P.length);
ok(P.filter(p=>p.g==='a').length===33&&P.filter(p=>p.g==='p').length===25,'33 adult, 25 pediatric');
const s127=P.filter(p=>p.num==='S-127').map(p=>p.t);
ok(s127.length===11,'S-127 split into 11: '+s127.join(' | '));
for(const t of ['Unstable Bradycardia','Supraventricular Tachycardia','Atrial Fibrillation / Flutter','Ventricular Tachycardia','Ventricular Fibrillation / Pulseless VT','Return of Spontaneous Circulation']) ok(s127.includes(t),'S-127 has '+t);
ok(P.filter(p=>p.num==='S-163').length===8,'S-163 split into 8');
for(const p of P){
  ok(p.parts.length>0,p.num+' '+p.t+': has parts');
  for(const [st,lvl,a] of p.parts){ ok(['BLS','ALS','BLS and ALS'].includes(lvl),p.t+': level '+lvl); ok(a.trim().length>0,p.t+' '+lvl+': text'); ok(!/DISCLAIMER|Page \d+ of \d+/.test(a),p.t+': no footer text'); }
  ok(!/DISCLAIMER|Page \d+ of \d+/.test(p.n),p.t+': notes have no footer text');
  ok(!/LBRT Color|TURQUOISE|Min after Birth/.test(p.parts.map(x=>x[2]).join('\n')+p.n),p.t+': charts left out');
}
const noBls=P.filter(p=>!p.parts.some(x=>x[1]!=='ALS'));
ok(noBls.length>=17,'ALS-only protocols (S-127/S-163 parts): '+noBls.length);
ok(P.find(p=>p.num==='S-121').n.startsWith('Note: If unable to ventilate effectively'),'S-121 note is in notes');
const ub=P.find(p=>p.num==='S-127'&&p.t==='Unstable Bradycardia');
ok(ub.parts[0][2].includes('Atropine 1 mg IV/IO, MR q3-5 min to max 3 mg*'),'bradycardia atropine line verbatim');
ok(ub.n.includes('External cardiac pacing'),'bradycardia footnotes in notes');
ok(!/[a-z]\s?Ⓐ[a-z]/.test(P.map(p=>p.parts.map(x=>x[2]).join('\n')).join('\n')),'no Ⓐ inside a word');

// --- every section passes when typed as shown (bullets, Ⓐ, footnote marks left out; >= for ≥)
const typed=a=>M.displayText(a).replace(/[•◦Ⓐ✪⁰¹²³⁴⁵⁶⁷⁸⁹‡†§*]/g,' ').replace(/≥/g,'>=').replace(/≤/g,'<=').replace(/\s+/g,' ').trim();
let secs=0, t0=Date.now();
for(const p of P){
  const all=p.parts.map(x=>x[2]).concat(p.n?[p.n]:[]);
  for(const a of all){
    const it={d:p.t,a,nw:1,ac:1}; secs++;
    for(const mode of ['keys','exact']){
      const g=M.gradeItem(it,typed(a),mode); ok(g.pass,`${p.num} ${p.t} (${mode}) typed as shown fails: ${JSON.stringify(g.missing).slice(0,200)}`);
    }
    const L=M.liveCheck(it,typed(a)+' ','exact'); ok(L.state==='ok',`${p.num} ${p.t}: live check on full text = ${L.state}`);
    const w=M.nextWord(it,'','exact'); ok(!!w,`${p.num} ${p.t}: next word at start`);
  }
}
// a changed number fails
const ub1={d:'x',a:ub.parts[0][2],nw:1,ac:1};
ok(!M.gradeItem(ub1,typed(ub.parts[0][2]).replace('max 3 mg','max 4 mg'),'keys').pass,'wrong number fails');
ok(!M.gradeItem(ub1,typed(ub.parts[0][2]).replace('Obtain 12-lead ECG',''),'keys').pass,'missing line fails');
console.log(`(${secs} sections, ${Date.now()-t0} ms) `+(fails?`${fails}/${n} FAILED`:`ALL PASS (${n})`));
