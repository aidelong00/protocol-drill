// Memorize acronyms: letters in order; spaces, case and punctuation don't matter.
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,nextWord,partialInfo:typeof partialInfo!=="undefined"?partialInfo:null,mnemonicOrder,mnemonicLetters,ADV};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++; console.log('FAIL:',m);} };
const it={d:'Adenosine',a:'F S D N H F S P',acr:1};
for(const t of ['FSDNHFSP','F S D N H F S P','fsdnhfsp','F, S, D, N, H, F, S, P','F-S-D-N-H-F-S-P','  f s d n h f s p  ']) for(const mode of ['keys','exact']) ok(M.gradeItem(it,t,mode).pass,`"${t}" passes (${mode})`);
const g=M.gradeItem(it,'FSDNFSP','keys'); ok(!g.pass&&JSON.stringify(g.missing)==='["letter 5 “H”"]'&&g.special,'a missing letter is named by position: '+JSON.stringify(g.missing));
const g2=M.gradeItem(it,'FSDNHFSPX','keys'); ok(!g2.pass&&g2.missing.includes('extra “X”'),'an extra letter fails: '+JSON.stringify(g2.missing));
const g3=M.gradeItem(it,'SFDNHFSP','keys'); ok(!g3.pass,'letters out of order fail');
const g4=M.gradeItem(it,'FSDNAFSP','keys'); ok(!g4.pass&&g4.missing.length===2,'a wrong letter: '+JSON.stringify(g4.missing));
ok(!M.gradeItem(it,'','keys').pass,'empty fails');
ok(g.res[0].parts.filter(p=>p.req&&!p.ok).map(p=>p.w).join('')==='H','the missing letter is marked in the answer');
ok(M.liveCheck(it,'X Y Z Q ','keys').state==='ok','no mistake warning on acronym cards');
ok(M.nextWord(it,'','keys')==='F'&&M.nextWord(it,'FSD','keys')==='N'&&M.nextWord(it,'F S D N H F S P','keys')===null,'next letter');
ok(M.nextWord(it,'FSX','keys')==='D','next letter after a wrong one is the right one for that spot');
if(M.partialInfo) ok(M.partialInfo(it,'FS','keys')===null,'no cut-off for acronyms');
// the letters for each view, from the real adverse effects
const ad=M.ADV.find(x=>x[0]==='Adenosine')[2];
ok(M.mnemonicOrder(ad,'book').map(x=>x[0]).join(' ')==='F S D N H F S P','Adenosine book order letters');
ok(M.mnemonicOrder(ad,'az').map(x=>x[0].toUpperCase()).join('')==='DFFHNPSS','Adenosine A-Z letters');
console.log(fails?`${fails} FAIL of ${n}`:`ALL PASS (${n})`); process.exit(fails?1:0);
