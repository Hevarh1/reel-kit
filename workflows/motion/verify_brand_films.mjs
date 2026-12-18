// Render authored brand fixtures and test geometry bounds across an offscreen→onscreen move.
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
for(const input of process.argv.slice(2)){
 const project=path.resolve(input),require=createRequire(path.join(project,'package.json'));
 const {buildMorphSurface}=await import(pathToFileURL(path.join(project,'src/reel-kit/MorphSurface.ts')));
 const far=buildMorphSurface((u,v)=>[800+u,v,0],8,8),near=buildMorphSurface((u,v)=>[u,v,0],8,8);
 assert.ok(far.boundingSphere.center.x>800);assert.ok(near.boundingSphere.center.x<1);assert.notEqual(far,near);
 assert.ok(Array.from(near.getAttribute('normal').array).every(Number.isFinite));far.dispose();near.dispose();
 assert.throws(()=>buildMorphSurface(()=>[NaN,0,0]));
 const {bundle}=require('@remotion/bundler'),{selectComposition,renderMedia}=require('@remotion/renderer');
 const serveUrl=await bundle({entryPoint:path.join(project,'src/index.ts'),rootDir:project}),chromiumOptions={gl:'angle'};
 const composition=await selectComposition({serveUrl,id:'main',chromiumOptions});
 const out=path.join(project,'exports');fs.mkdirSync(out,{recursive:true});
 await renderMedia({serveUrl,composition,codec:'h264',scale:.5,concurrency:1,chromiumOptions,outputLocation:path.join(out,'brand-proof.mp4')});
 const plan=JSON.parse(fs.readFileSync(path.join(project,'brand-plan.json'),'utf8'));
 const report={status:'rendered_needs_visual_review',brand:plan.brand.name,language:plan.language,subject:plan.subject,bounds_regression:'passed',frames:composition.durationInFrames,proof:'brand-proof.mp4',note:'Four-second silent authored integration proof; not an automatic finished commercial.'};
 fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
}
