// Spoken / spelled-out forms (voice to text): each case swaps a phrase in a card's answer for how people say it.
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,displayText,BUILTIN,PROTOS};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++;console.log('FAIL:',m);} };
const typed=a=>M.displayText(a).replace(/[•◦Ⓐ✪⁰¹²³⁴⁵⁶⁷⁸⁹‡†§*]/g,' ').replace(/≥/g,'>=').replace(/≤/g,'<=').replace(/\s+/g,' ').trim();
const prot=(num,title,lvl)=>{ const p=M.PROTOS.find(p=>p.num===num&&(!title||p.t===title)); const a=lvl==='Notes'?p.n:p.parts.find(x=>x[1]===lvl)[2]; return {d:p.t,a,nw:1,ac:1}; };
const drug=(deck,name)=>M.BUILTIN.find(d=>d.id===deck).items.find(i=>i.d===name);
const live=(it,t,mode)=>{ let s=''; for(const w of t.split(/\s+/)){ s+=w+' '; const st=M.liveCheck(it,s,mode).state; if(st==='stop') return 'stop at '+w; } return 'ok'; };
// [item, [[from,to],...], label, expectPass]
const C=[
  [prot('S-127','Unstable Bradycardia','ALS'),[['If SBP <90 mmHg and rales','If systolic blood pressure less than 90 and rales'],['MR q3-5 min','may repeat every 3 to 5 minutes']],'SBP spoken, mmHg left out, MR spoken',true],
  [prot('S-127','Unstable Bradycardia','ALS'),[['If SBP <90 mmHg and rales','If SBP less than 90 millimeters of mercury and rales']],'mmHg spoken',true],
  [prot('S-127','Unstable Bradycardia','ALS'),[['If SBP <90 mmHg and rales','If SBP greater than 90 and rales']],'greater than for < fails',false],
  [prot('S-127','Unstable Bradycardia','ALS'),[['If SBP <90 mmHg and rales','If SBP less than 80 and rales']],'wrong number still fails',false],
  [prot('S-127','Unstable Bradycardia','ALS'),[['titrate to SBP >=90 mmHg','titrate to SBP greater than or equal to 90']],'greater than or equal to',true],
  [prot('S-121','','BLS'),[['O2 PRN','oxygen as needed']],'O2 = oxygen, PRN = as needed',true],
  [prot('S-121','','BLS'),[['O2 PRN','02 as needed']],'zero-two typed for O2',true],
  [prot('S-139','Trauma','ALS'),[['Maintain EtCO2 35-45 mmHg PRN','Maintain end tidal CO2 35 to 45 as needed']],'EtCO2 spoken, mmHg left out',true],
  [prot('S-139','Trauma','ALS'),[['Maintain EtCO2 35-45 mmHg PRN','Maintain end-tidal carbon dioxide 35-45 mm Hg PRN']],'end-tidal carbon dioxide, mm Hg',true],
  [prot('S-123','','ALS'),[['(RR<12, SpO2<96%, or EtCO2 >=40 mmHg)','(respiratory rate less than 12, SpO2 less than 96 percent, or end tidal CO2 greater than or equal to 40)']],'RR, percent, spoken signs',true],
  [prot('S-123','','ALS'),[['(RR<12, SpO2<96%, or EtCO2 >=40 mmHg)','(RR<12, SpO2<96%, and EtCO2 >=40 mmHg)']],'and for or still fails',false],
  [prot('S-133','','ALS'),[['Direct to labor/delivery area BHO','Direct to labor/delivery area base hospital order']],'BHO spoken',true],
  [prot('S-133','','ALS'),[['IV/IO BHPO','IV/IO base hospital physician order']],'BHPO spoken',true],
  [prot('S-127','CPR / Arrhythmias','BLS'),[['O2 and/or ventilate with BVM','oxygen and/or ventilate with bag valve mask'],['Apply AED','Apply automated external defibrillator'],['Contact BH for additional','Contact base hospital for additional']],'BVM, AED, BH spoken',true],
  [prot('S-127','CPR / Arrhythmias','BLS'),[['Monitor O2 saturation','Monitor oxygen saturation']],'oxygen saturation',true],
  [prot('S-127','CPR / Arrhythmias','BLS'),[['Monitor O2 saturation','Monitor SpO2']],'SpO2 for O2 saturation',true],
  [prot('S-127','CPR / Arrhythmias','ALS'),[['IV/IO','IV slash IO'],['ET/PAA without','endotracheal/PAA without'],['NG/OG tube','nasogastric/orogastric tube'],['Minimize interruption of compressions (<5 sec)','Minimize interruption of compressions (less than 5 seconds)']],'slash, ET, NG/OG, seconds',true],
  [prot('S-122','','ALS'),[['Epinephrine 1:1,000 (1 mg/mL) 0.5 mg IM, MR x2 q5 min','Epinephrine 1 to 1,000 (1 milligram per milliliter) 0.5 milligrams intramuscular, may repeat times 2 every 5 minutes']],'ratio, per, units, routes, times',true],
  [prot('S-122','','ALS'),[['Epinephrine 1:1,000 (1 mg/mL) 0.5 mg IM, MR x2 q5 min','Epinephrine 1:10,000 (1 mg/mL) 0.5 mg IM, MR x2 q5 min']],'wrong ratio fails',false],
  [prot('S-168','','BLS'),[['SBP <70 mmHg + (2x age in years)','SBP less than 70 plus (2 times age in years)']],'plus, times',true],
  [prot('S-139','Trauma','BLS'),[['tilt patient to the left 30°','tilt patient to the left 30 degrees']],'30 degrees',true],
  [prot('S-139','Trauma','BLS'),[['tilt patient to the left 30°','tilt patient to the left 30']],'30 without degrees',true],
  [prot('S-123','','BLS'),[['If patient is unconscious, NPO','If patient is unconscious, nothing by mouth']],'NPO spoken',true],
  [prot('S-121','','ALS'),[['decreasing LOC','decreasing level of consciousness'],['Monitor/ECG','Monitor/EKG']],'LOC, EKG',true],
  [prot('S-127','Ventricular Fibrillation / Pulseless VT','ALS'),[['CPR','cardiopulmonary resuscitation']],'CPR spoken',true],
];
for(const [it,subs,label,want] of C){
  if(!it){ ok(false,label+': no card'); continue; }
  let t=typed(it.a); let miss=subs.find(([f])=>!t.includes(f)); if(miss){ ok(false,`${label}: "${miss[0]}" not in answer: ${t.slice(0,160)}`); continue; }
  for(const [f,to] of subs) t=t.split(f).join(to);
  for(const mode of ['keys','exact']){ const g=M.gradeItem(it,t,mode); ok(g.pass===want,`${label} (${mode}) expected ${want?'pass':'fail'}: ${JSON.stringify(g.missing).slice(0,200)}`);
    if(want){ const L=live(it,t,mode); ok(L==='ok',`${label} (${mode}) live: ${L}`); } }
}
// More spelled-out forms on whichever card uses the abbreviation (checked automatically)
const SPOKEN=[['NS','normal saline'],['ALS','advanced life support'],['SOB','shortness of breath'],['TIA','transient ischemic attack'],['MDI','metered dose inhaler'],
  ['CPAP','continuous positive airway pressure'],['STEMI','ST elevation myocardial infarction'],['COPD','chronic obstructive pulmonary disease'],['ODT','orally disintegrating tablet'],
  ['BSA','body surface area'],['D10','dextrose 10'],['TKO','to keep open'],['C-spine','cervical spine'],['ED','emergency department'],['AICD','automatic implantable cardioverter defibrillator'],
  ['TAH','total artificial heart'],['VAD','ventricular assist device'],['MCI','mass casualty incident'],['AMA','against medical advice'],['BPM','beats per minute'],['EMS','emergency medical services'],
  ['HOB','head of bed'],['AAA','abdominal aortic aneurysm'],['EJ','external jugular'],['LBRT','length-based resuscitation tape'],['COWS','clinical opiate withdrawal scale'],['D50','dextrose 50'],
  ['cmH2O','centimeters of water'],['BVM','bag-valve-mask'],['PRN','as needed'],['L/min','liters per minute'],['lbs','pounds'],['mg/dL','milligrams per deciliter'],['mA','milliamps'],['°F','degrees Fahrenheit']];
const ALL=[]; M.PROTOS.forEach(p=>{ p.parts.forEach(x=>ALL.push({d:p.t,a:x[2],nw:1,ac:1,lab:p.num+' '+p.t+' '+x[1]})); if(p.n) ALL.push({d:p.t,a:p.n,nw:1,ac:1,lab:p.num+' '+p.t+' notes'}); });
M.BUILTIN.forEach(d=>d.items.forEach(i=>ALL.push(Object.assign({},i,{lab:d.id+' '+i.d}))));
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
for(const [ab,sp] of SPOKEN){
  const re=new RegExp('(^|[^A-Za-z0-9-])'+esc(ab)+'(?![A-Za-z0-9-])');
  const its=ALL.filter(i=>re.test(typed(i.a))); if(!its.length){ ok(false,`${ab}: on no card`); continue; }
  let bad=0;
  for(const it of its){ const t=typed(it.a).replace(new RegExp('(^|[^A-Za-z0-9-])'+esc(ab)+'(?![A-Za-z0-9-])','g'),(m,a)=>a+sp);
    for(const mode of ['keys','exact']){ const g=M.gradeItem(it,t,mode); if(!g.pass){ bad++; if(bad<=2) console.log(`  ${ab} -> "${sp}" fails on ${it.lab} (${mode}): ${JSON.stringify(g.missing).slice(0,160)}`); } } }
  ok(bad===0,`${ab} = "${sp}" on all ${its.length} cards that use it (${bad} fails)`);
}
console.log(fails?`${fails}/${n} FAILED`:`ALL PASS (${n})`);
