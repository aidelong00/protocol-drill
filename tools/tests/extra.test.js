// Extra words: any word you add that isn't in P-115 counts as a mistake (the user's Acetaminophen case:
// "management of mild, moderate, and acute pain" for "Management of acute pain" passed before).
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,fixTargets,displayText,optsOf,BUILTIN};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++; if(fails<20) console.log('FAIL:',m);} };
const card=(d,name)=>M.BUILTIN.find(x=>x.id===d).items.find(i=>i.d.startsWith(name));
const G=(it,t,mode)=>M.gradeItem(it,t,mode);
const ac=card('ind','Acetaminophen');
for(const mode of ['keys','exact']){
  const g=G(ac,'management of mild, moderate, and acute pain',mode);
  ok(!g.pass,`Acetaminophen "mild, moderate, and acute" fails (${mode})`);
  ok(JSON.stringify(g.missing)===JSON.stringify(['extra “mild moderate”']),`names the extra words (${mode}): ${JSON.stringify(g.missing)}`);
  ok(g.mistakes.length===1,`one mistake (${mode}): ${g.mistakes.length}`);
  ok(M.fixTargets(ac.a,g,M.optsOf(ac)).length===1,`one part to fix (${mode})`);
  ok(!G(ac,'management of acute and chronic pain',mode).pass,`"acute and chronic" fails (${mode})`);
  ok(!G(ac,'management of acute pain and fever',mode).pass,`"and fever" fails (${mode})`);
  ok(!G(ac,'management of mild acute pain',mode).pass,`"mild acute" fails (${mode})`);
  const sub=G(ac,'management of severe pain',mode);
  ok(!sub.pass&&JSON.stringify(sub.missing)===JSON.stringify(['acute'])&&sub.mistakes.length===1,`wrong word is one mistake, not named twice (${mode}): ${JSON.stringify(sub.missing)}`);
  ok(G(ac,'Management of acute pain',mode).pass,`verbatim passes (${mode})`);
}
ok(G(ac,'the management of the acute pain','keys').pass,'small words still fine with Word for word off');
// still forgiven: doubled words, split words, a joining "and", typos
const cc=card('notes','Calcium Chloride'); const CC=M.displayText(cc.a);
for(const mode of ['keys','exact']){
  ok(G(cc,CC.replace('Administer calcium chloride','Administer calcium calcium chloride'),mode).pass,`"calcium calcium chloride" passes (${mode})`);
  ok(G(cc,CC.replace('elemental calcium','elemental calcium calcium'),mode).pass,`"calcium calcium" passes (${mode})`);
}
const on=card('notes','Ondansetron'); const ON=M.displayText(on.a);
for(const mode of ['keys','exact']) ok(G(on,ON.replace('ST-segment','ST segment').replace('co-administered','co administered'),mode).pass,`split words pass (${mode})`);
const bn=card('moa','Buprenorphine'); const BN=M.displayText(bn.a);
for(const mode of ['keys','exact']) ok(G(bn,BN.replace(/mu-opioid/g,'mu opioid'),mode).pass,`"mu opioid" passes (${mode})`);
// an extra word inside a long mechanism, and an extra adverse effect, fail
const om=card('moa','Ondansetron'); const OM=M.displayText(om.a);
for(const mode of ['keys','exact']){
  const g=G(om,OM.replace('serotonin antagonism','strong serotonin antagonism'),mode);
  ok(!g.pass&&g.missing.some(x=>/strong/.test(x)),`extra "strong" in Ondansetron mechanism fails (${mode}): ${JSON.stringify(g.missing)}`);
}
const adv=M.BUILTIN.find(x=>x.id==='adv').items.find(i=>typeof M.displayText(i.a)==='string');
const AV=M.displayText(adv.a);
ok(G(adv,AV,'keys').pass,'adverse effects verbatim passes');
ok(!G(adv,AV+', alopecia','keys').pass,'an adverse effect not on the card fails');
// the live warning already flags an extra word; Check now agrees with it
let typed='', st='ok'; for(const w of 'Management of mild, moderate, and acute pain'.split(' ')){ typed+=w+' '; const s=M.liveCheck(ac,typed,'keys').state; if(s!=='ok'){ st=s; break; } }
ok(st!=='ok','mistake warning flags "mild moderate" too');
console.log(fails?`${fails} FAIL of ${n}`:`ALL PASS (${n})`); process.exit(fails?1:0);
