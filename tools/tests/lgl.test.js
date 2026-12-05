// LGL = Lown-Ganong-Levine (either one or both, any hyphenation; typos in the long name forgiven like WPW)
const fs=require('fs');
const html=fs.readFileSync('/home/claude/protocol-drill/index.html','utf8');
const core=html.split('/*CORE-START*/')[1].split('/*CORE-END*/')[0];const data=html.split('/*DATA-START*/')[1].split('/*DATA-END*/')[0];
const M=new Function(core+data+';return {gradeItem,liveCheck,nextWord,BUILTIN};')();
let fails=0,n=0; const ok=(c,m)=>{ n++; if(!c){fails++; console.log('FAIL:',m);} };
const it=M.BUILTIN.find(x=>x.id==='contra').items.find(i=>i.d.startsWith('Lidocaine'));
const pre='Cardiac pre-excitation syndromes, e.g., Wolff-Parkinson-White (WPW) syndrome, ';
const live=t=>{ let typed=''; for(const w of t.split(' ')){ typed+=w+' '; const s=M.liveCheck(it,typed,'keys').state; if(s!=='ok') return s; } return 'ok'; };
for(const [c,want] of [['Lown-Ganong-Levine (LGL) syndrome',1],['LGL syndrome',1],['Lown-Ganong-Levine syndrome',1],['Lown Ganong Levine syndrome',1],
  ['lown ganong levine (lgl) syndrome',1],['Lown-Ganog-Levine syndrome',1],['Lown Ganong Levin syndrome',1],['LGS syndrome',0],['syndrome',0],['Lown-Ganong-Levine (WPW) syndrome',0]])
  for(const mode of ['keys','exact']){ const g=M.gradeItem(it,pre+c,mode); ok(g.pass===!!want,`"${c}" (${mode}) pass=${g.pass} ${JSON.stringify(g.missing)}`); if(want&&mode==='keys') ok(live(pre+c)==='ok',`live "${c}"`); }
ok(M.gradeItem(it,'Cardiac pre-excitation syndromes, e.g., WPW syndrome, LGL syndrome','keys').pass,'both short forms');
ok(M.gradeItem(it,'Cardiac pre-excitation syndromes, e.g., Wolff-Parkinson-Whit syndrome, LGL syndrome','keys').pass,'hyphenated WPW typo');
console.log(fails?`${fails} FAIL of ${n}`:`ALL PASS (${n})`); process.exit(fails?1:0);
