// Read upstream's trusted, plain-data catalog; never evaluate user plans.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {loadLibrary, CATEGORIES} from '../../vendor/cinetic/skills/cinetic/kit/scripts/library-catalog.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'../..');
const kit=path.join(root,'vendor/cinetic/skills/cinetic/kit');
const entries=loadLibrary(kit).map(entry=>{
  const stem=`src/kit/library/${CATEGORIES[entry.category].folder}/${entry.name}`;
  const source=stem+(fs.existsSync(path.join(kit,stem+'.tsx'))?'.tsx':'.ts');
  const code=fs.readFileSync(path.join(kit,source),'utf8');
  const split=/Array\.from\(text\)|\btext\.split\(['"]['"]\)|\.chars\b|\bby=['"]char/.test(code);
  return {...entry,engine:'remotion',source:`vendor/cinetic/skills/cinetic/kit/${source}`,
    guide:`vendor/cinetic/skills/cinetic/references/${CATEGORIES[entry.category].doc}`,
    joined_script:split?'adapt_required':entry.category==='type'?'whole_run_review':'use_safe_text_for_labels',
    audit:split?'Separates characters or uses character positions. Do not use unchanged on Kurdish/Arabic; animate a fully shaped line or word mask instead.':'Source inventoried; not individually certified for Kurdish. Use ReelText for labels and inspect actual frames.'};
});
fs.writeFileSync(path.join(here,'catalog.json'),JSON.stringify({version:1,source:'Leonxlnx/cinetic',entries},null,2)+'\n');
console.log(`Indexed ${entries.length} components in ${Object.keys(CATEGORIES).length} categories.`);
