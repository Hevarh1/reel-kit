// Generate bilingual fixtures from trusted upstream demos; no user source evaluation.
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';
const project=path.resolve(process.argv[2]);const require=createRequire(path.join(project,'package.json'));const ts=require('typescript');
const original=path.join(project,'src/films/library'),dest=path.join(project,'src/films/library-ckb');fs.mkdirSync(dest,{recursive:true});
let translated=0;
const visible=new Set(['prompt','answer','question','reply','greeting','message','heading','left','right','word','text','title','label','subtitle','body','description','placeholder','app','statement','before','after','words','labels','tags','from','to']);
const technical=new Set(['left','right','top','bottom','center','grade','natural','ltr','rtl','const','let','await','return','import','export','function','true','false','null','undefined']);
const phrase=s=>{const h=[...s].reduce((a,c)=>a+c.charCodeAt(0),0);const short=['نوێ','جووڵە','بیرۆکە','دیمەن','ڕەنگ'];const long=['بیرۆکەت زیندوو بکەوە','کارەکانت ڕێک بخە','شێوازێکی نوێ تاقی بکەوە'];return s.length<12?short[h%short.length]:long[h%long.length];};
for(const file of fs.readdirSync(original).filter(f=>f.endsWith('.tsx'))){
 const source=fs.readFileSync(path.join(original,file),'utf8');const sf=ts.createSourceFile(file,source,ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX);const edits=[];
 function ancestor(node,test){for(let p=node.parent;p;p=p.parent)if(test(p))return p;return null;}
 function visit(n){
  if(ts.isJsxText(n)&&/[A-Za-z]/.test(n.text.trim())){edits.push([n.getStart(sf),n.getEnd(),phrase(n.text.trim())]);translated++;}
  if(ts.isStringLiteral(n)&&/[A-Za-z]/.test(n.text)&&!technical.has(n.text)&&!/[#/<>{}\\]|\.(?:svg|jpg|png|tsx|js)|https?:|rgba\(|linear-gradient|^img\//.test(n.text)){
   let human=false;
   if(ts.isJsxAttribute(n.parent)){
    const attr=n.parent.name.getText(sf),tag=n.parent.parent.parent.tagName.getText(sf);
    human=visible.has(attr)||(attr==='name'&&!['Icon','Label','Brand'].includes(tag));
   }
   if(ts.isPropertyAssignment(n.parent)){
    const key=n.parent.name.getText(sf).replace(/['"]/g,'');human=visible.has(key);
   }
   const prop=ancestor(n,p=>ts.isPropertyAssignment(p));if(prop&&['body','description','labels','lines'].includes(prop.name.getText(sf).replace(/['\"]/g,'')))human=true;
   if(ancestor(n,p=>ts.isVariableDeclaration(p)&&/^(feed|SLOTS)$/.test(p.name.getText(sf))))human=true;
   const attr=ancestor(n,p=>ts.isJsxAttribute(p));
   if(attr&&['words','lines','labels'].includes(attr.name.getText(sf)))human=true;
   if(ts.isCallExpression(n.parent)&&n.parent.expression.getText(sf)==='demo'&&n.parent.arguments[1]===n)human=true;
   if(ancestor(n,p=>ts.isVariableDeclaration(p)&&/CODE|TOKENS|DIFF|FILES/.test(p.name.getText(sf))))human=false;
   if(human){edits.push([n.getStart(sf),n.getEnd(),JSON.stringify(phrase(n.text))]);translated++;}else if(ancestor(n,p=>ts.isVariableDeclaration(p)&&p.name.getText(sf)==='CODE')&&/^'[^']+'$/.test(n.text)){edits.push([n.getStart(sf),n.getEnd(),JSON.stringify("'تیم'")]);translated++;}
  }
  ts.forEachChild(n,visit);
 }
 visit(sf);let out=source;for(const[a,b,s]of edits.sort((a,b)=>b[0]-a[0]))out=out.slice(0,a)+s+out.slice(b);
 if(file==='ReelType.tsx')out=out.replace('block={{ index: 3,','block={{ index: 2,');
 if(file==='ReelCamera.tsx')out=out.replace(/<CaretCam text="[^"]*"/, '<CaretCam text="بیرۆکەکانت بە شێوازێکی نوێ زیندوو بکەوە"');
 fs.writeFileSync(path.join(dest,file),out);
}
fs.mkdirSync(path.join(project,'src/audit'),{recursive:true});fs.copyFileSync(new URL('./audit/Observer.tsx',import.meta.url),path.join(project,'src/audit/Observer.tsx'));
const names=['Type','Turns','Fx','Camera','Ui','Hosts','Objects','Grounds','Designs'];
let imports="import React from 'react';import {AbsoluteFill,Composition,Freeze,registerRoot,useCurrentFrame} from 'remotion';import {ScriptScope} from './reel-kit/compat/ScriptScope';import {SceneFrame} from './reel-kit/SceneFrame';import {Observer} from './audit/Observer';\n";
for(const [i,name]of names.entries())for(const lang of ['en','ckb'])imports+=`import {SEGMENTS as s${i}${lang}} from './films/library${lang==='ckb'?'-ckb':''}/Reel${name}';\n`;
const catalog=JSON.parse(fs.readFileSync(new URL('./catalog.json',import.meta.url))).entries;
const groups=names.map((_,i)=>`...s${i}en`).join(',');
const text=imports+`const originals=[${groups}];const localized=[${names.map((_,i)=>`...s${i}ckb`).join(',')}];
const requested=${JSON.stringify(catalog.map(e=>({name:e.name,category:e.category,reel:e.reel})))};
const cases=requested.flatMap(e=>['en','ckb'].map(language=>{const s=(language==='en'?originals:localized).find(s=>s.name===(e.reel.shownIn??e.name));if(!s)throw Error('Missing fixture '+e.name);return {...e,language,segment:s};}));
export const CASES=cases;const SAMPLES=24;
const Audit:React.FC<{category:string}>=({category})=>{const f=useCurrentFrame(),list=cases.filter(c=>category==='all'||c.category===category),c=list[Math.floor(f/SAMPLES)],phase=f%SAMPLES;const offset=c.reel.shownIn?c.reel.from-c.segment.from:0;const span=c.reel.shownIn?c.reel.to-c.reel.from:c.segment.dur-1;const local=offset+Math.round(span*phase/(SAMPLES-1));const Demo=c.segment.render;
return <ScriptScope key={c.name+c.language} language={c.language}><Freeze frame={local}><Demo n={1} name={c.name}/></Freeze><div dir="ltr" style={{position:'absolute',left:12,top:8,zIndex:2147483647,font:'16px sans-serif',padding:'4px 9px',background:'#111',color:'#fff'}}>{c.name+' / '+c.language+' / '+local}</div></ScriptScope>;};
const Portrait:React.FC=()=>{const f=useCurrentFrame(),c=cases[Math.floor(f/2)],phase=f%2,local=Math.round((c.segment.dur-1)*(phase?.7:.35)),Demo=c.segment.render;return <ScriptScope key={c.name+c.language} language={c.language}><div style={{position:'absolute',left:100,top:600}}><SceneFrame width={880} height={495}><Freeze frame={local}><Demo n={1} name={c.name}/></Freeze></SceneFrame></div><Observer key={f} name={c.name} language={c.language} frame={local}/></ScriptScope>;};
const Root=()=> <>${['all',...new Set(catalog.map(e=>e.category))].map(category=>`<Composition id="audit-${category}" component={Audit} defaultProps={{category:'${category}'}} durationInFrames={${catalog.filter(e=>category==='all'||e.category===category).length*2*24}} fps={30} width={1920} height={1080}/>`).join('')}<Composition id="audit-portrait-dom" component={Portrait} durationInFrames={768} fps={30} width={1080} height={1920}/></>;
registerRoot(Root);
`;
fs.writeFileSync(path.join(project,'src/audit.tsx'),text);
fs.writeFileSync(path.join(project,'audit-manifest.json'),JSON.stringify({version:1,entries:catalog.map(e=>({name:e.name,category:e.category,reel:e.reel})),languages:['en','ckb'],samplesPerCase:24,translatedStrings:translated,coverage:'Sampled motion across each upstream fixture duration; native 1920x1080 composition. Portrait needs a subject-specific composition.'},null,2));
console.log({entries:catalog.length,cases:catalog.length*2,translatedStrings:translated});
