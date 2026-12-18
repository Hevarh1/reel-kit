// Capture browser DOM evidence explicitly; the CLI intentionally discards browser logs.
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';
const project=path.resolve(process.argv[2]),require=createRequire(path.join(project,'package.json'));
const {bundle}=require('@remotion/bundler');const {renderMedia,selectComposition}=require('@remotion/renderer');
const serveUrl=await bundle({entryPoint:path.join(project,'src/audit.tsx'),rootDir:project});
const chromiumOptions={gl:'angle'};
const composition=await selectComposition({serveUrl,id:'audit-portrait-dom',chromiumOptions});
const records=[];
await renderMedia({serveUrl,composition,codec:'h264',outputLocation:path.join(project,'audit/portrait-dom.mp4'),scale:.25,concurrency:1,chromiumOptions,
 onBrowserLog:entry=>{if(entry.text?.startsWith('REEL_AUDIT_DOM ')){records.push(JSON.parse(entry.text.slice('REEL_AUDIT_DOM '.length)));}},
 onProgress:p=>{if(p.renderedFrames%100===0)process.stderr.write('DOM frames '+p.renderedFrames+'/768\n');}
});
const unique=[...new Map(records.map(r=>[r.name+'|'+r.language+'|'+r.frame,r])).values()];
fs.writeFileSync(path.join(project,'audit/dom.json'),JSON.stringify(unique,null,2));
console.log({observations:unique.length,components:new Set(unique.map(r=>r.name)).size});
