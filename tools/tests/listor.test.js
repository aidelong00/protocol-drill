// The "or" that ends a comma list may be left out (user's Activated Charcoal case), but "and" in its place fails.
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,nextWord,displayText,refOf,BUILTIN,PROTOS};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++; if(fails<25) console.log('FAIL:',m);} };
const card=(d,name)=>M.BUILTIN.find(x=>x.id===d).items.find(i=>i.d.startsWith(name));
const ac=card('contra','Activated Charcoal');
for(const mode of ['keys','exact']){
  const P=(t,want,m)=>{ const g=M.gradeItem(ac,t,mode); ok(g.pass===want,`${m} (${mode}): pass=${g.pass} ${JSON.stringify(g.missing)}`); return g; };
  P('Caustic agents, hydrocarbons, or liquid ingestions (e.g., alcohols)',true,'verbatim');
  P('Caustic agents, hydrocarbons, liquid ingestions (e.g., alcohols)',true,'list "or" left out');
  const g=P('Caustic agents, hydrocarbons, and liquid ingestions (e.g., alcohols)',false,'"and" for the list "or"');
  ok(JSON.stringify(g.missing)==='["“and” for “or”"]'&&g.mistakes.length===1,`names "and" for "or" (${mode}): ${JSON.stringify(g.missing)}`);
  P('Caustic agents, hydrocarbons and liquid ingestions (e.g., alcohols)',false,'"and" for "or", no comma');
  P('Caustic agents, liquid ingestions (e.g., alcohols)',false,'a list item left out still fails');
}
ok(M.gradeItem(ac,'Caustic agents, hydrocarbons, liquid ingestons alcohol','keys').pass,"the user's answer passes (Word for word off)");
ok(M.nextWord(ac,'Caustic agents, hydrocarbons, ','keys')==='or','next word still shows the "or"');
ok(M.nextWord(ac,'Caustic agents, hydrocarbons, liquid ','keys')==='ingestions','next word after leaving "or" out');
let typed='',st='ok'; for(const w of 'Caustic agents, hydrocarbons, liquid ingestions (e.g., alcohols)'.split(' ')){ typed+=w+' '; const s=M.liveCheck(ac,typed,'keys').state; if(s!=='ok'){st=s;break;} }
ok(st==='ok','no mistake warning when the "or" is left out');
// every list "or" on the cards and in the protocols: leaving it out passes, "and" in its place fails
const typedOf=a=>M.displayText(a).replace(/[•◦Ⓐ✪⁰¹²³⁴⁵⁶⁷⁸⁹‡†§*]/g,' ').replace(/≥/g,'>=').replace(/≤/g,'<=').replace(/\s+/g,' ').trim();
const items=[]; for(const d of M.BUILTIN) for(const i of d.items) if(typeof i.a==='string') items.push(i);
for(const p of M.PROTOS) for(const a of p.parts.map(x=>x[2]).concat(p.n?[p.n]:[])) items.push({d:p.t,a,nw:1,ac:1});
let cnt=0;
for(const it of items){ const r=M.refOf(it.a,it.phr); if(!r.toks.some(t=>t.lor)) continue;
  const T=typedOf(it.a); if(!M.gradeItem(it,T,'keys').pass) continue;
  const re=/, or /g; let mm; while((mm=re.exec(T))){ cnt++;
    const drop=T.slice(0,mm.index)+', '+T.slice(mm.index+5), swap=T.slice(0,mm.index)+', and '+T.slice(mm.index+5);
    for(const mode of ['keys','exact']){ if(!M.gradeItem(it,T,mode).pass) continue;
      ok(M.gradeItem(it,drop,mode).pass,`${it.d}: leaving out ", or" at ${mm.index} passes (${mode}) ${JSON.stringify(M.gradeItem(it,drop,mode).missing)}`);
      if(!it.lenient) ok(!M.gradeItem(it,swap,mode).pass,`${it.d}: "and" for ", or" at ${mm.index} fails (${mode})`); } } }
ok(cnt>=35,'list "or"s checked: '+cnt);
console.log(fails?`${fails} FAIL of ${n}`:`ALL PASS (${n}; ${cnt} list "or"s)`); process.exit(fails?1:0);
