"""Reel Kit compatibility overlays. Upstream vendor source stays immutable."""
from pathlib import Path
import json,re,shutil
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CARET_VARIANTS={'CaretFollow','CaretCam'}
WORD_VARIANTS={'PartStack','InlineChip','SplitWord','LetterRewrite'}
# These effects draw isolated character spans/geometry. Use full word units instead.
CHAR_UNITS={'BlurSweep','RollType','TrackedType','LightWord','DropWord','ArcToss','GatherLine','EatSquares','OutlineFill','RandomFill','TypeHead','MarkPhrase','LockupType','TumbleLockup','ConstructType'}


def _direction(code,name):
    if 'data-reel-motion-units' in code:return code
    code,n=re.subn(r'export const '+name+r'\b','const Native'+name,code,count=1)
    if n!=1:raise ValueError('Missing directional component '+name)
    code="import {joined} from '../../../reel-kit/compat/ScriptScope';\n"+code
    code+=f'\nexport const {name}:React.FC<React.ComponentProps<typeof Native{name}>>=(p)=><div data-reel-motion-units="{name}" dir={{joined((p as any).text??(p as any).name)?"rtl":"ltr"}} style={{{{position:"absolute",inset:0}}}}><Native{name} {{...p}}/></div>;\n'
    return code


def apply(project):
    project=Path(project)
    target=project/'src/reel-kit/compat';target.mkdir(parents=True,exist_ok=True)
    for p in (HERE/'compat').glob('*'):
        if p.is_file():shutil.copy2(p,target/p.name)
    shutil.copy2(HERE/'ReelText.tsx',project/'src/reel-kit/ReelText.tsx')
    for name in ['SceneFrame.tsx','ActiveScene.tsx','CinematicSequence.tsx','MorphSurface.ts']:
        if not (project/'src/reel-kit'/name).exists():shutil.copy2(HERE/'recipes'/name,project/'src/reel-kit'/name)
    entries=json.loads((HERE/'catalog.json').read_text())['entries'];changes=[]
    for entry in entries:
        path=project/entry['source'].split('/kit/',1)[1]
        code=path.read_text()
        if '// Reel Kit compatibility v1' in code:
            if entry['name'] in CHAR_UNITS:code=_direction(code,entry['name']);path.write_text(code)
            changes.append({'name':entry['name'],'adaptation':'whole-word RTL layout' if entry['name'] in WORD_VARIANTS else 'joined word units; native choreography'})
            continue
        name=entry['name']; additions=[]
        if name in WORD_VARIANTS or name in CARET_VARIANTS:
            pattern=r'export const '+name+r'\b'
            code,n=re.subn(pattern,'const Native'+name,code,count=1)
            if n!=1:raise ValueError('Missing component export '+name)
            additions.append("import {JoinedCaret} from '../../../reel-kit/compat/JoinedCaret';") if name in CARET_VARIANTS else None
            additions.append("import {JoinedType,joinedProps} from '../../../reel-kit/compat/JoinedType';")
            code+=f"\nexport const {name}:React.FC<React.ComponentProps<typeof Native{name}>>=(p)=>joinedProps(p)?<{"JoinedCaret" if name in CARET_VARIANTS else "JoinedType"} kind=\"{name}\" p={{p}}/>:<Native{name} {{...p}}/>;\n"
        elif name in CHAR_UNITS:
            code=code.replace('Array.from(text)','motionUnits(text)').replace('Array.from(name)','motionUnits(name)')
            code=code.replace('text.split(\'\')','motionUnits(text)')
            code=code.replace('useTextLayout, ','').replace(', useTextLayout','')
            code=code.replace("import { useTextLayout } from '../../type';",'')
            additions.extend(["import {motionUnits} from '../../../reel-kit/compat/ScriptScope';",
                              "import {useMotionLayout as useTextLayout} from '../../../reel-kit/compat/MotionLayout';"])
        if additions:
            if name in CHAR_UNITS:code=_direction(code,name)
            path.write_text('// Reel Kit compatibility v1\n'+'\n'.join(additions)+'\n'+code)
            changes.append({'name':name,'adaptation':'whole-word RTL layout' if name in WORD_VARIANTS else 'joined word units; native choreography'})
    head=project/'src/kit/library/type/TypeHead.tsx';h=head.read_text()
    h=h.replace('const n = times.filter((t) => frame >= t).length;', 'const n = Math.min(chars.length, times.filter((t) => frame >= t).length);')
    h=h.replace('const lastC = L.chars[Math.max(0, n - 1)];','const lastC = L.chars[Math.max(0, n - 1)];\n  const reelRtl=/[\\u0600-\\u06ff]/u.test(text);const shownBoxes=L.chars.slice(0,Math.max(1,n));const reelMin=Math.min(...shownBoxes.map(g=>g.x)),reelMax=Math.max(...shownBoxes.map(g=>g.x+g.width));') if 'const reelRtl=' not in h else h
    h=h.replace("const left = align === 'left' ? (x ?? width * 0.1) : (x ?? width / 2) - wNow / 2;", "const left = align === 'left' ? (x ?? width * 0.1) : reelRtl?(x??width/2)-(reelMax+reelMin)/2:(x??width/2)-wNow/2;")
    h=h.replace('left: wNow + size * 0.04,','left: (reelRtl?(n>0?lastC.x:reelMax):wNow) + size * 0.04,')
    head.write_text(h)
    for host in (project/'src/kit/library/hosts').glob('*.tsx'):
        h=re.sub(r'(fontFamily: fonts\.mono,)(?! direction:)', r"\1 direction:'ltr', unicodeBidi:'isolate',", host.read_text())
        host.write_text(h)
    editor=project/'src/kit/library/hosts/VSCodeWindow.tsx'
    s=editor.read_text().replace("<div style={{ position: 'absolute', left: 0, top: 4, right: 0, fontFamily: HOST_MONO,", "<div dir=\"ltr\" style={{ direction:'ltr', textAlign:'left', position: 'absolute', left: 0, top: 4, right: 0, fontFamily: HOST_MONO,")
    editor.write_text(s)
    # Native word choreography is retained; only its LTR geometry is corrected.
    ink=project/'src/kit/library/type/InkLine.tsx';s=ink.read_text()
    if 'const reelRtl=' not in s:
        s=s.replace('  const ws = L.words.map((w) => w.width);', '  const reelRtl=L.words.length>1&&L.words[0].x>L.words[L.words.length-1].x;\n  const ws = L.words.map((w) => w.width);')
        s=s.replace('w.x - (L.words[i - 1].x + L.words[i - 1].width)', '(reelRtl?L.words[i-1].x-(w.x+w.width):w.x-(L.words[i-1].x+L.words[i-1].width))')
        s=s.replace('return { xs, left, right, scale };','return reelRtl?{xs:xs.map((x,i)=>-x-ws[i]),left:-right,right:-left,scale}:{xs,left,right,scale};')
        ink.write_text(s)
    ticker=project/'src/kit/library/type/WordTicker.tsx';s=ticker.read_text()
    s=s.replace('L.words[b].x + L.words[b].width - L.words[a].x;', 'Math.max(...L.words.slice(a,b+1).map(g=>g.x+g.width))-Math.min(...L.words.slice(a,b+1).map(g=>g.x));')
    s=s.replace('return cx - span(a, j) / 2 - L.words[a].x;', 'return cx-span(a,j)/2-Math.min(...L.words.slice(a,j+1).map(g=>g.x));')
    s=s.replace('(1 - arrive(i)) * width * 0.45;', '(1-arrive(i))*width*.45*((i>0?L.words[i].x<L.words[i-1].x:L.words[0].x>L.words[L.words.length-1].x)?-1:1);')
    ticker.write_text(s)
    face=project/'src/kit/library/type/FaceCycle.tsx';s=face.read_text()
    if 'const reelRtl=' not in s:
        s=s.replace('  const w0 = L.words[0].x;', '  const reelRtl=L.words.length>1&&L.words[0].x>L.words[L.words.length-1].x;\n  const w0 = L.words[0].x;')
        s=s.replace('L.words[n - 1].x + L.words[n - 1].width - w0;', 'Math.max(...L.words.slice(0,n).map(g=>g.x+g.width))-Math.min(...L.words.slice(0,n).map(g=>g.x));')
        s=s.replace('(x ?? width / 2) - half;', '(reelRtl?(x??width/2)+half-L.words[0].width:(x??width/2)-half);')
        face.write_text(s)
    tokens=project/'src/kit/library/type/TokenBlocks.tsx';s=tokens.read_text()
    if '// Reel Kit token positions' not in s:
        s='// Reel Kit token positions: actual shaped glyph bounds; code stays LTR.\n'+s
        s=s.replace('lineHeight: 1.2 } as const;', "lineHeight: 1.2, direction:'ltr' } as const;")
        s=s.replace('const L = useTextLayout(longest, style);', "const L = useTextLayout(all.join('\\n'), style);")
        s=s.replace('  lines.forEach((line, li) => {', '  let lineOffset=0;\n  lines.forEach((line, li) => {')
        s=s.replace('const X = x0 + col * adv;', 'const tokenGlyphs=L.chars.slice(lineOffset+col,lineOffset+col+len);const minX=tokenGlyphs.length?Math.min(...tokenGlyphs.map(g=>g.x)):0;const tokenWidth=tokenGlyphs.length?Math.max(...tokenGlyphs.map(g=>g.x+g.width))-minX:0;\n      const X = x0 + minX;')
        s=s.replace('width: len * adv + adv * 0.2,', 'width: tokenWidth + adv * 0.2,')
        s=s.replace('    });\n  });\n  return <>{out}</>;', "    });\n    lineOffset+=Array.from(all[li]).length+1;\n  });\n  return <div dir=\"ltr\" style={{{{position:'absolute',inset:0}}}}>{out}</div>;".replace('{{{{','{{').replace('}}}}','}}'))
        tokens.write_text(s)
    # Shared UI ink typing formerly wrapped each Kurdish character in a separate span.
    ui=project/'src/kit/library/ui/_shared.tsx';s=ui.read_text()
    if '// Reel Kit joined UI' not in s:
        needle='  const frame = useUiFrame();\n  return (\n    <>\n      {text.split(\'\').map'
        replace="  const frame = useUiFrame();\n  if(joined(text)){const count=times.filter(t=>frame>=t).length;return <span style={{color,fontFamily:'ReelVazirmatn',direction:'rtl',unicodeBidi:'isolate'}}>{text.slice(0,count)}</span>;}\n  return (\n    <>\n      {text.split('').map"
        if needle not in s:raise ValueError('InkTyped source changed; review compatibility patch.')
        s=s.replace(needle,replace)
        ui.write_text("// Reel Kit joined UI\nimport {joined,motionUnits} from '../../../reel-kit/compat/ScriptScope';\n"+s)
    handle=project/'src/kit/library/ui/HandleGather.tsx';s=handle.read_text()
    if 'motionUnits(text)' not in s:
        handle.write_text("import {motionUnits} from '../../../reel-kit/compat/ScriptScope';\n"+s.replace("text.split('')",'motionUnits(text)'))
    fonts=project/'src/kit/fonts.ts';f=fonts.read_text();f=f.replace('Inter Variable, Inter, sans-serif','Inter Variable, Inter, ReelVazirmatn, sans-serif');fonts.write_text(f)
    handle.write_text(_direction(handle.read_text(),'HandleGather'))
    stat=project/'src/kit/library/ui/StatCount.tsx';s=stat.read_text().replace("fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap'","fontVariantNumeric: 'tabular-nums', direction:'ltr', whiteSpace: 'nowrap'");stat.write_text(s)
    # Measurement must use the same script face/direction as the visible scope.
    typ=project/'src/kit/type.tsx';s=typ.read_text()
    if '// Reel Kit script metrics' not in s:
        for signature in ['export const useTextWidth = (text: string, style: React.CSSProperties) => {',
                          'export const useTextLayout = (text: string, style: React.CSSProperties): TextLayout => {']:
            if signature not in s:raise ValueError('Text measurement source changed.')
            s=s.replace(signature,signature+'\n  style=useScriptStyle(text,style);')
        typ.write_text("// Reel Kit script metrics\nimport {useScriptStyle} from '../reel-kit/compat/ScriptScope';\n"+s)
    s=typ.read_text().replace("<span style={{ display: 'inline-flex', fontVariantNumeric:", "<span dir=\"ltr\" style={{ direction:'ltr', display: 'inline-flex', fontVariantNumeric:").replace('import {scriptStyle}', 'import {useScriptStyle}').replace('style=scriptStyle(', 'style=useScriptStyle(');typ.write_text(s)
    shared=project/'src/kit/library/type/_shared.tsx';s=shared.read_text()
    if '// Reel Kit shaped raster' not in s:
        s=s.replace('const chars = Array.from(text);',"const chars = joined(text)?[text]:Array.from(text);")
        s=s.replace("ctx.fillStyle = '#fff';","ctx.direction=joined(text)?'rtl':'ltr';ctx.textAlign='left';\n        ctx.fillStyle = '#fff';")
        shared.write_text("// Reel Kit shaped raster\nimport {joined} from '../../../reel-kit/compat/ScriptScope';\n"+s)
    s=shared.read_text()
    s=s.replace('import {joined}', 'import {joined,useScriptStyle}')
    s=s.replace('const { font, size, weight = 600, cell, threshold = 0.42, tracking = 0 } = o;', "const { font:sourceFont, size, weight = 600, cell, threshold = 0.42, tracking = 0 } = o;const font=useScriptStyle(text,{fontFamily:sourceFont}).fontFamily as string;")
    pixel='> = ({ text, size, font, weight, color, cell, baseline, height }) => {'
    if pixel+'\n  font=' not in s:s=s.replace(pixel,pixel+'\n  font=useScriptStyle(text,{fontFamily:font}).fontFamily as string;')
    pixel_draw="ctx.direction=joined(text)?'rtl':'ltr';ctx.textAlign='left';"
    s=s.replace(pixel_draw*2,pixel_draw)
    if pixel_draw+'ctx.fillText(text, 0, baseline / cell);' not in s:s=s.replace('ctx.fillText(text, 0, baseline / cell);',pixel_draw+'ctx.fillText(text, 0, baseline / cell);')
    s=s.replace('return b.x + b.width - a.x;', 'const chosen=L.words.slice(0,Math.min(n,L.words.length));return Math.max(...chosen.map(g=>g.x+g.width))-Math.min(...chosen.map(g=>g.x));')
    s=s.replace('return cx - w;', 'const rtl=L.words.length>1&&L.words[0].x>L.words[L.words.length-1].x;return rtl?cx+w-L.words[0].width:cx-w;')
    shared.write_text(s)
    (project/'reel-kit-compatibility.json').write_text(json.dumps({'version':1,'adaptations':changes,'shared':['RTL font metrics','whole-run raster','joined UI typing','word selection handles']},indent=2)+'\n')
    return changes
