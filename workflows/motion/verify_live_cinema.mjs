// Render an authored integration fixture and verify actual incoming scene clocks.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
for(const input of process.argv.slice(2)){
 const project=path.resolve(input),require=createRequire(path.join(project,'package.json'));
 const {bundle}=require('@remotion/bundler'),{selectComposition,renderMedia}=require('@remotion/renderer');
 const serveUrl=await bundle({entryPoint:path.join(project,'src/index.ts'),rootDir:project});
 const chromiumOptions={gl:'angle'},composition=await selectComposition({serveUrl,id:'main',chromiumOptions});
 const observations=[],out=path.join(project,'exports');fs.mkdirSync(out,{recursive:true});
 await renderMedia({serveUrl,composition,codec:'h264',scale:.5,concurrency:1,chromiumOptions,outputLocation:path.join(out,'live-cinema-proof.mp4'),
  onBrowserLog:r=>{if(r.text?.startsWith('REEL_CLOCK '))observations.push(JSON.parse(r.text.slice(11)));}});
 const unique=[...new Map(observations.map(r=>[r.id+'|'+r.global,r])).values()];
 const checks=[['b',90,0],['b',105,15],['b',126,36],['b',169,79],['c',170,0],['c',190,20],['c',202,32],['c',239,69]];
 for(const [id,global,local] of checks){const found=unique.find(r=>r.id===id&&r.global===global);assert.ok(found,`Missing ${id} at ${global}`);assert.equal(found.local,local,`Clock restarted for ${id} at ${global}`);}
 const report={status:'passed',checks:checks.map(([id,global,local])=>({id,global,local})),observations:unique.length,language:unique[0]?.language,frames:composition.durationInFrames,proof:'live-cinema-proof.mp4',note:'Silent bilingual integration proof; authored fixture, not a generated finished promo.'};
 fs.writeFileSync(path.join(out,'clock-verification.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}
