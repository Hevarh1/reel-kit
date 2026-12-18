"""Prompt-directed films using Cinetic Studio, without executing plan-supplied code.

The connected coding assistant authors the plan. This module validates and renders
its concrete scenes; it is not a local language model or a keyword prompt parser.
"""
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / 'vendor/cinetic'
SCRIPTS = BUNDLE / 'skills/cinetic-studio/scripts'
REFERENCES = BUNDLE / 'skills/cinetic-studio/references'
FONT = Path(__file__).parent / 'fonts/Inter.ttf'
KURDISH_FONT = Path(__file__).parent / 'fonts/Vazirmatn.ttf'
FONTS = {'inter':FONT,'vazirmatn':KURDISH_FONT}
COLORS = re.compile(r'^#[0-9a-fA-F]{6}$')
TOPICS = {'direction': 'launch.md', 'effects': 'effects.md',
          'type': 'type-and-vfx.md', 'tools': 'tools.md'}
EXTRA_TOPICS = {'overview':Path(__file__).parent/'CAPABILITIES.md',
                'kurdish':Path(__file__).parent/'KURDISH.md',
                **{name:BUNDLE/'skills/cinetic/references'/file for name,file in
                   [('library','library.md'),('designs','worlds.md'),('camera','motion/camera.md'),
                    ('sound','sound-design.md'),('rendering','rendering.md')]}}
INKS = ('Cobalt', 'Coral', 'Lagoon')
TRANSITIONS = ('cut','bands','resolution','seam','matte','ink','focus','passing','light')


def guidance(topic='direction'):
    if topic not in TOPICS and topic not in EXTRA_TOPICS:
        raise ValueError('Unknown motion guide.')
    guide=EXTRA_TOPICS[topic] if topic in EXTRA_TOPICS else REFERENCES/TOPICS[topic]
    return {'topic': topic, 'guide': guide.read_text(),
            'skill': str(BUNDLE / 'skills/cinetic-studio/SKILL.md'),
            'studio_skill': (BUNDLE / 'skills/cinetic-studio/SKILL.md').read_text(),
            'workflow': str(ROOT / 'skill/motion.md'),
            'note': 'You are the director. Write original scenes from the brief; the renderer does not interpret natural language. Read the skill and effects guide before planning.'}


def number(value, name, low=-100000, high=100000):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f'{name} must be finite and between {low} and {high}.')
    return value


def color(value):
    if not isinstance(value, str) or not COLORS.fullmatch(value):
        raise ValueError('Use six-digit #RRGGBB colors.')
    return value


def local_asset(value, workspace, suffixes):
    if not isinstance(value, str) or not value or '\x00' in value:
        raise ValueError('Provide a local asset path.')
    source = Path(value)
    resolved = (source if source.is_absolute() else workspace / source).resolve(strict=True)
    if not resolved.is_relative_to(workspace.resolve()) or not resolved.is_file():
        raise ValueError('Assets must be regular files inside the project workspace.')
    if resolved.suffix.lower() not in suffixes:
        raise ValueError('Unsupported asset extension: ' + resolved.suffix)
    return resolved


def only_keys(data, keys, name):
    if not isinstance(data, dict) or set(data) - set(keys):
        raise ValueError(f'{name} contains unsupported fields: {set(data) - set(keys) if isinstance(data, dict) else type(data).__name__}')


ANIMATED = {'x', 'y', 'scale', 'rotation', 'opacity', 'reveal'}
def validate(plan, workspace):
    """Validate the complete plan before importing graphics libraries or writing output."""
    only_keys(plan, {'version','width','height','fps','scenes','audio','language','direction'}, 'plan')
    if plan.get('direction','auto') not in ('auto','rtl','ltr'):raise ValueError('Invalid plan direction.')
    if plan.get('language','auto') not in ('auto','ckb','en','ar','fa','ku'):raise ValueError('Unsupported text language.')
    if plan.get('version') != 1:
        raise ValueError('Use motion plan version 1.')
    for key, default in [('width',1080),('height',1920)]:
        n=number(plan.get(key,default),key,240,3840)
        if not isinstance(n,int) or n%2: raise ValueError('Canvas dimensions must be even integers.')
    fps=number(plan.get('fps',60),'fps',1,60)
    if not isinstance(fps,int): raise ValueError('fps must be an integer.')
    scenes=plan.get('scenes')
    if not isinstance(scenes,list) or not 1 <= len(scenes) <= 60:
        raise ValueError('Author between 1 and 60 scenes before rendering.')
    total=0; count=0
    for scene in scenes:
        only_keys(scene,{'kind','duration','background','ink','elements','transition','transition_seconds','effect_color'},'scene')
        duration=number(scene.get('duration'),'duration',.1,120);total+=duration
        if duration*fps<1 or abs(duration*fps-round(duration*fps))>1e-6:
            raise ValueError('Scene durations must span a whole number of frames at the chosen fps.')
        color(scene.get('background','#faf9f6'))
        if 'effect_color' in scene:color(scene['effect_color'])
        kind=scene.get('kind','canvas')
        if kind not in ('canvas','jump'): raise ValueError('Scene kind must be canvas or jump.')
        if kind=='jump':
            if duration != 5: raise ValueError('The original Jump shot lasts exactly five seconds.')
            if scene.get('ink','Cobalt') not in INKS: raise ValueError('Unknown Jump ink.')
        if scene.get('transition','cut') not in TRANSITIONS:
            raise ValueError('Unknown transition; choose from '+', '.join(TRANSITIONS))
        number(scene.get('transition_seconds',min(.3,duration)),'transition_seconds',.05,min(1,duration))
        elements=scene.get('elements',[])
        if not isinstance(elements,list):raise ValueError('elements must be a list.')
        count+=len(elements)
        for el in elements:
            only_keys(el,{'type','x','y','scale','rotation','opacity','reveal','fill','stroke','stroke_width','width','height','radius','text','size','font','weight','commands','src','keyframes','direction','language','reveal_from'},'element')
            typ=el.get('type')
            if typ not in ('text','rect','ellipse','path','image'):raise ValueError('Unknown element type.')
            for prop in ANIMATED|{'width','height','radius','size','stroke_width','weight'}:
                if prop in el:number(el[prop],prop)
            if 'fill' in el and el['fill']!='none':color(el['fill'])
            if 'stroke' in el:color(el['stroke'])
            if el.get('size',64)<=0 or el.get('scale',1)<=0 or el.get('width',1)<=0 or el.get('height',1)<=0:
                raise ValueError('Sizes, dimensions and scales must be positive.')
            for prop in ('opacity','reveal'):
                if prop in el:number(el[prop],prop,0,1)
            if typ=='text':
                if not isinstance(el.get('text'),str) or not el['text'].strip() or len(el['text'])>250 or '\n' in el['text']:
                    raise ValueError('Text elements need one visible line, up to 250 characters.')
                if el.get('direction','auto') not in ('auto','ltr','rtl'):raise ValueError('Invalid text direction.')
                if el.get('language','auto') not in ('auto','ckb','en','ar','fa','ku'):raise ValueError('Unsupported text language.')
                if el.get('reveal_from','auto') not in ('auto','left','right'):raise ValueError('Invalid reveal direction.')
                if 'font' in el and el['font'] not in FONTS:local_asset(el['font'],workspace,{'.ttf','.otf'})
            if typ=='image':local_asset(el.get('src'),workspace,{'.png','.jpg','.jpeg','.webp'})
            if typ=='path':
                commands=el.get('commands');arity={'M':2,'L':2,'Q':4,'C':6,'Z':0}
                if not isinstance(commands,list) or not 1<=len(commands)<=2000:raise ValueError('Provide path commands.')
                for cmd in commands:
                    if not isinstance(cmd,list) or not cmd or cmd[0] not in arity or len(cmd)!=arity[cmd[0]]+1:
                        raise ValueError('Path commands are M/L/Q/C/Z with their numeric coordinates.')
                    for v in cmd[1:]:number(v,'path coordinate')
            keys=el.get('keyframes',[])
            if not isinstance(keys,list) or len(keys)>100:raise ValueError('Use at most 100 keyframes per element.')
            previous=-1
            for key in keys:
                only_keys(key,ANIMATED|{'t','ease'},'keyframe')
                t=number(key.get('t'),'keyframe time',0,duration)
                if t<=previous:raise ValueError('Keyframe times must strictly increase.')
                previous=t
                if key.get('ease','smooth') not in ('linear','smooth','arrive','settle'):raise ValueError('Unknown easing.')
                for prop in ANIMATED & key.keys():
                    number(key[prop],prop,0 if prop in ('opacity','reveal') else .001 if prop=='scale' else -100000,1 if prop in ('opacity','reveal') else 100000)
    if count>3000 or total>180:raise ValueError('Limit a film to 3000 elements and 180 seconds.')
    audio=plan.get('audio')
    if audio is not None:
        only_keys(audio,{'music','volume','start','effects'},'audio')
        if audio.get('music'):local_asset(audio['music'],workspace,{'.mp3','.wav','.m4a','.flac','.ogg','.aac','.opus'})
        number(audio.get('volume',.4),'music volume',0,2)
        number(audio.get('start',0),'music start',0,86400)
        effects=audio.get('effects',[])
        if not isinstance(effects,list) or len(effects)>120:raise ValueError('Use at most 120 sound effects.')
        for cue in effects:
            only_keys(cue,{'time','kind','volume'},'sound cue')
            number(cue.get('time'),'sound cue time',0,total-.001)
            number(cue.get('volume',.3),'effect volume',0,1)
            if cue.get('kind') not in ('impact','tick','whoosh'):raise ValueError('Unknown sound effect.')
    return total


def create_project(folder, brief, *, starter='original', width=1080, height=1920, ink='Cobalt',language='auto',engine='studio'):
    from library import brief_packet
    packet=brief_packet(brief,language)
    if engine=='remotion':
        from remotion_project import create
        return create(folder,brief,width=width,height=height,language=language)
    if engine!='studio':raise ValueError('Choose studio or remotion.')
    if not isinstance(brief,str) or not brief.strip() or len(brief)>20000:raise ValueError('Provide a brief of 1–20000 characters.')
    if starter not in ('original','jump'):raise ValueError('Choose original or jump.')
    plan={'version':1,'width':width,'height':height,'fps':60,'language':packet['language'],
          'direction':packet['direction'],'scenes':[]}
    if starter=='jump':plan['scenes']=[{'kind':'jump','duration':5,'ink':ink}]
    # Validate settings even for an intentionally unauthored project.
    validate({**plan,'scenes':plan['scenes'] or [{'duration':1}]},folder.resolve())
    folder.mkdir(parents=False,exist_ok=False)
    (folder/'assets').mkdir();(folder/'exports').mkdir()
    (folder/'brief.md').write_text('# Film brief\n\n'+brief.strip()+'\n',encoding='utf-8')
    (folder/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    (folder/'direction.json').write_text(json.dumps(packet,indent=2,ensure_ascii=False)+'\n')
    (folder/'BEATS.md').write_text('# Film plan\n\n## Promise and opening candidates\n\n## Timed words and reading windows\n\n## Visual transformations and handoffs\n\n## Sound contacts\n\n## Polish findings\n')
    (folder/'CREDITS.md').write_text('# Credits\n\nCinetic Studio: Leonxlnx, MIT.\nFonts: Inter and Vazirmatn, SIL Open Font License.\nList supplied media and the actual soundtrack terms before delivery.\n')
    (folder/'DIRECTOR.md').write_text(
        '# Direct this film\n\nRead '+str(ROOT/'skill/motion.md')+' first.\n\n'
        'Brief: `brief.md`. Author `plan.json` from the actual idea. Do not render an empty original plan. '
        'The Jump starter is the upstream five-second reference, not a newly authored film.\n\n'
        'For motion beyond the declarative renderer, author original `film.py` using Cinetic stage, lettering and effects. '
        'Run custom source through the coding agent terminal; the MCP renderer intentionally accepts data only.\n',encoding='utf-8')
    return {'project':str(folder),'plan':str(folder/'plan.json'),'brief':brief,
            'status':'ready_to_render' if starter=='jump' else 'needs_original_direction',
            'next':'Read motion_guidance and the director workflow. Write the timed script and original scene plan; preview its hardest transition before the full render.'}


def load_engine():
    for path in (SCRIPTS,BUNDLE/'examples/jump'):
        if str(path) not in sys.path:sys.path.insert(0,str(path))
    import cv2, numpy, skia, stage, fx, lettering
    return cv2,numpy,skia,stage,fx,lettering


def build(plan,workspace):
    seconds=validate(plan,workspace)
    cv,np,sk,st,fx,lettering=load_engine()
    width,height=plan.get('width',1080),plan.get('height',1920);fps=plan.get('fps',60)
    scenes=plan['scenes'];starts=[];cursor=0;prepared=[]
    for scene in scenes:
        starts.append(cursor);cursor+=scene['duration'];items=[]
        for el in scene.get('elements',[]):
            item={'data':el}
            if el['type']=='text':
                from motion_text import shape,direction_of,has_joined_script
                choice=el.get('font')
                file=(FONTS[choice] if choice in FONTS else local_asset(choice,workspace,{'.ttf','.otf'})) if choice else (KURDISH_FONT if has_joined_script(el['text']) else FONT)
                axes={'wght':el.get('weight',450)} if file in FONTS.values() else None
                if file==FONT:axes['opsz']=min(32,max(14,el.get('size',100)))
                direction=el.get('direction',plan.get('direction','auto'))
                item['direction']=direction_of(el['text'],direction)
                item['line']=shape(file,el['text'],axes=axes,direction=direction,language=el.get('language',plan.get('language','auto')))
            elif el['type']=='image':
                item['image']=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(local_asset(el['src'],workspace,{'.png','.jpg','.jpeg','.webp'}))))
                if item['image'] is None:raise ValueError('Image could not be decoded.')
            elif el['type']=='path':
                path=sk.Path()
                for cmd in el['commands']:
                    {'M':path.moveTo,'L':path.lineTo,'Q':path.quadTo,'C':path.cubicTo,'Z':path.close}[cmd[0]](*cmd[1:])
                item['path']=path
            items.append(item)
        prepared.append(items)

    def props(el,t):
        out={p:el.get(p,1 if p in ('scale','opacity','reveal') else 0) for p in ANIMATED}
        for prop in ANIMATED:
            keys=[{'t':0,prop:out[prop]}]+[k for k in el.get('keyframes',[]) if prop in k]
            for a,b in zip(keys,keys[1:]):
                if t<b['t']:
                    if b['t']==a['t']:out[prop]=b[prop];break
                    p=max(0,min(1,(t-a['t'])/(b['t']-a['t'])))
                    mode=b.get('ease','smooth')
                    if mode=='smooth':p=p*p*(3-2*p)
                    elif mode=='arrive':p=1-(1-p)**4
                    elif mode=='settle':p=1-(1-p)**3*math.cos(5.1*p)
                    out[prop]=a[prop]+(b[prop]-a[prop])*p;break
                out[prop]=b[prop]
        return out

    def draw(index,t):
        scene=scenes[index];surface=sk.Surface(width,height);c=surface.getCanvas()
        c.clear(sk.ColorSetRGB(*bytes.fromhex(scene.get('background','#faf9f6')[1:])))
        if scene.get('kind')=='jump':
            import spring
            # Keep all native choreography visible; landscape shot on a portrait paper gate.
            scale=min(width/1920,height/1080)
            c.save();c.translate((width-1920*scale)/2,(height-1080*scale)/2);c.scale(scale,scale)
            spring.draw(c,min(299,t*60),scene.get('ink','Cobalt'),backdrop=False);c.restore()
        for item in prepared[index]:
            el=item['data'];p=props(el,t);c.save();c.translate(p['x'],p['y']);c.rotate(p['rotation']);c.scale(p['scale'],p['scale'])
            opacity=max(0,min(1,p['opacity']));paint=sk.Paint(AntiAlias=True)
            paint.setColor(sk.ColorSetRGB(*bytes.fromhex((el.get('fill','#101416') if el.get('fill')!='none' else '#101416')[1:])));paint.setAlphaf(opacity)
            typ=el['type'];w=el.get('width',200);h=el.get('height',100)
            if typ=='text':
                path=item['line'].place(el.get('size',100),0,0,align=.5,center_ink=True).path
            elif typ=='path':path=item['path']
            else:
                path=sk.Path();rect=sk.Rect.MakeXYWH(-w/2,-h/2,w,h)
                if typ=='ellipse':path.addOval(rect)
                else:path.addRoundRect(rect,el.get('radius',0),el.get('radius',0))
            bounds=path.computeTightBounds()
            if p['reveal']<1:
                reveal=max(0,min(1,p['reveal']));side=el.get('reveal_from','auto')
                right=side=='right' or side=='auto' and item.get('direction')=='rtl'
                left=bounds.right()-bounds.width()*reveal if right else bounds.left()
                end=bounds.right() if right else bounds.left()+bounds.width()*reveal
                c.clipRect(sk.Rect.MakeLTRB(left,bounds.top(),end,bounds.bottom()))
            if typ=='image':c.drawImageRect(item['image'],sk.Rect.MakeXYWH(-w/2,-h/2,w,h),sk.SamplingOptions(sk.FilterMode.kLinear),paint)
            elif el.get('fill')!='none':c.drawPath(path,paint)
            if el.get('stroke'):
                paint.setColor(sk.ColorSetRGB(*bytes.fromhex(el['stroke'][1:])));paint.setAlphaf(opacity)
                paint.setStyle(sk.Paint.kStroke_Style);paint.setStrokeWidth(el.get('stroke_width',2));c.drawPath(path,paint)
            c.restore()
        return surface.makeImageSnapshot().toarray(colorType=sk.kRGB_888x_ColorType)[:,:,:3].copy()

    prepared_transitions={}

    def transition_state(index,length):
        if index not in prepared_transitions:
            old=draw(index-1,scenes[index-1]['duration']-1/fps)
            target=draw(index,length)
            def coverage(plate,background):
                ground=np.array(tuple(bytes.fromhex(background[1:])),np.float32)
                return np.clip(np.max(np.abs(plate.astype(np.float32)-ground),axis=2)/32,0,1)
            a=coverage(old,scenes[index-1].get('background','#faf9f6'))
            b=coverage(target,scenes[index].get('background','#faf9f6'))
            if not b.any() or b.min()>.5:
                yy,xx=np.indices((height,width),dtype=np.float32)
                front=fx.Front(np.hypot(xx-width*.5,yy-height*.5))
            else:front=fx.Front.from_mask(b,cell=8,jitter=.03,seed=index)
            transfer=fx.Transfer(a,b,count=2200,seed=index,bend=(width*.06,-height*.05),spread=4) if a.any() and b.any() else None
            prepared_transitions[index]=(old,front,transfer)
        return prepared_transitions[index]

    def frame(t,i):
        index=max(j for j,start in enumerate(starts) if t>=start) if t>=0 else 0
        local=max(0,t-starts[index]);current=draw(index,local)
        transition=scenes[index].get('transition','cut');length=scenes[index].get('transition_seconds',min(.3,scenes[index]['duration']))
        if index and transition!='cut' and local<length:
            p=local/length
            if transition in ('matte','ink','light'):old,front,transfer=transition_state(index,length)
            else:old=draw(index-1,scenes[index-1]['duration']-1/fps)
            if transition=='bands':current=fx.bands(old,current,p,cuts=[height//3,2*height//3],order=[.4,0,1],blur=12)
            elif transition=='resolution':current=fx.coarse_cut(old,current,p,cell=48,origin=(width//2,height//2))
            elif transition=='seam':current=fx.split(old,current,p,axis='x')
            elif transition in ('matte','light'):
                coverage,rim=front.at(p)
                current=fx.matte(old,current,coverage)
                if transition=='light':current=fx.spill(current,rim,tuple(bytes.fromhex(scenes[index].get('effect_color','#76cfff')[1:])),radius=18,gain=.6)
            elif transition=='ink':
                if transfer is None:current=front.cut(old,current,p)
                elif p<=0:current=old
                else:
                    coverage=transfer.at(p,sigma=1.2)
                    a=np.array(tuple(bytes.fromhex(scenes[index-1].get('background','#faf9f6')[1:])),np.float32)
                    b=np.array(tuple(bytes.fromhex(scenes[index].get('background','#faf9f6')[1:])),np.float32)
                    ground=np.empty_like(current);ground[:]=np.rint(a*(1-p)+b*p).astype(np.uint8)
                    pigment=np.empty_like(current);pigment[:]=tuple(bytes.fromhex(scenes[index].get('effect_color','#315cce')[1:]))
                    current=fx.matte(ground,pigment,coverage)
                    # Let the landed ink acquire its exact target color in the final few frames.
                    if p>.82:current=fx.matte(current,draw(index,length),np.full((height,width),(p-.82)/.18,np.float32))
            elif transition=='focus':current=old if p<=0 else fx.rack(current,p,shift=(0,18),sigma=6,border='extend')
            elif transition=='passing':
                tile=np.dstack((current,np.full((height,width),255,np.uint8)))
                q=1-(1-p)**3
                current=fx.stamp(old,tile,(width*(1.5-q),height*.5),travel=(-width*3*(1-p)**2/(length*fps),0),shutter=.36)
        return current
    return frame,seconds


def check_output(output,workspace,suffix):
    output=output.resolve()
    if not output.is_relative_to(workspace.resolve()) or output.suffix.lower()!=suffix:
        raise ValueError(f'Choose a {suffix} output inside the workspace.')
    if output.exists():raise FileExistsError('Choose a fresh output filename.')
    if not output.parent.is_dir():raise ValueError('Output directory must exist.')
    return output


def preview(plan,output,workspace,times):
    output=check_output(output,workspace,'.png');duration=validate(plan,workspace)
    if not isinstance(times,list) or not 1<=len(times)<=16:raise ValueError('Choose 1–16 sample times.')
    for t in times:number(t,'sample time',0,duration-1/plan.get('fps',60))
    frame,_=build(plan,workspace);cv,np,*_=load_engine()
    h=480;w=round(h*plan.get('width',1080)/plan.get('height',1920));tiles=[]
    for t in times:
        tile=cv.resize(frame(t,round(t*plan.get('fps',60))),(w,h),interpolation=cv.INTER_AREA)
        tile=cv.copyMakeBorder(tile,0,30,0,0,cv.BORDER_CONSTANT,value=(24,24,24))
        cv.putText(tile,f'{t:.2f}s',(8,h+21),cv.FONT_HERSHEY_SIMPLEX,.5,(245,245,245),1,cv.LINE_AA);tiles.append(tile)
    ok,png=cv.imencode('.png',cv.cvtColor(np.concatenate(tiles,axis=1),cv.COLOR_RGB2BGR))
    if not ok:raise RuntimeError('Preview encoding failed.')
    with output.open('xb') as file:file.write(png.tobytes())
    return {'output':str(output),'samples':times}


def render(plan,output,workspace):
    output=check_output(output,workspace,'.mp4');frame,seconds=build(plan,workspace)
    cv,np,sk,st,*_=load_engine();cv.setNumThreads(1)
    fps=plan.get('fps',60);width=plan.get('width',1080);height=plan.get('height',1920)
    cuts=[];elapsed=0
    for scene in plan['scenes'][:-1]:elapsed+=scene['duration'];cuts.append(round(elapsed*fps))
    # Extra shutter samples around the native Jump ink contact; bounded elsewhere.
    def samples(t):
        start=0
        for scene in plan['scenes']:
            if start<=t<start+scene['duration']:
                if scene.get('kind')=='jump' and 3.70<=t-start<=3.90:return 6
                break
            start+=scene['duration']
        return 2
    with tempfile.TemporaryDirectory(prefix='reel-motion-') as temp:
        picture=Path(temp)/'picture.mp4'
        st.render(frame,picture,seconds,width=width,height=height,fps=fps,samples=samples,shutter=.36,cuts=cuts,threads=2)
        audio=plan.get('audio')
        if audio:
            import wave
            rate=48000;n=round(seconds*rate);mix=np.zeros((n,2),np.float32)
            if audio.get('music'):
                source=local_asset(audio['music'],workspace,{'.mp3','.wav','.m4a','.flac','.ogg','.aac','.opus'})
                raw=subprocess.check_output(['ffmpeg','-v','error','-protocol_whitelist','file,pipe','-ss',str(audio.get('start',0)),'-i',str(source),'-t',str(seconds),'-ar',str(rate),'-ac','2','-f','f32le','-'])
                bed=np.frombuffer(raw,np.float32).reshape(-1,2);length=min(n,len(bed));mix[:length]+=bed[:length]*audio.get('volume',.4)
            for j,cue in enumerate(audio.get('effects',[])):
                start=round(cue['time']*rate);length=min(round(.45*rate),n-start);t=np.arange(length)/rate;rng=np.random.default_rng(j)
                if cue['kind']=='impact':pulse=np.sin(2*np.pi*(110*t+25*(1-np.exp(-t*22))))*np.exp(-t*18)
                elif cue['kind']=='tick':pulse=np.sin(2*np.pi*1800*t)*np.exp(-t*95)
                else:pulse=rng.normal(0,.3,length)*np.sin(np.pi*t/.45)**2
                mix[start:start+length]+=pulse[:,None]*cue.get('volume',.3)
            mix*=np.minimum(1,(n-np.arange(n))/(rate*.35))[:,None]
            peak=float(np.max(np.abs(mix)))
            if peak>.98:mix*=.98/peak
            wav=Path(temp)/'mix.wav'
            with wave.open(str(wav),'wb') as f:
                f.setnchannels(2);f.setsampwidth(2);f.setframerate(rate);f.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
            final=Path(temp)/'final.mp4'
            subprocess.run(['ffmpeg','-v','error','-n','-i',str(picture),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-3:LRA=7','-ar','48000','-ac','2','-c:a','aac','-b:a','192k','-t',str(seconds),'-movflags','+faststart',str(final)],check=True,timeout=300)
        else:final=picture
        # Exclusive destination creation also prevents a competing render overwriting it.
        import shutil
        with output.open('xb') as dest,final.open('rb') as source:shutil.copyfileobj(source,dest)
    return {'output':str(output),'seconds':seconds,'fps':fps,'width':width,'height':height,
            'audio':bool(audio),'next':'Inspect the exported file with Cinetic review.py; listen and review at phone size.'}


def review(movie,report_folder,workspace,silent=False):
    movie=local_asset(str(movie),workspace,{'.mp4','.mov','.m4v'})
    report_folder=report_folder.resolve()
    if not report_folder.is_relative_to(workspace.resolve()) or report_folder==workspace.resolve():
        raise ValueError('Choose a report folder inside the workspace.')
    report_folder.mkdir(exist_ok=False)
    command=[sys.executable,str(SCRIPTS/'review.py'),str(movie),'--out',str(report_folder),'--web','--max-peak','-1','--html']
    if silent:command.append('--silent')
    result=subprocess.run(command,capture_output=True,text=True,timeout=900)
    report=report_folder/'report.json'
    if not report.is_file():raise RuntimeError('Export review failed: '+(result.stderr or result.stdout)[-2000:])
    data=json.loads(report.read_text())
    return {'passed':not data.get('errors'),'report':data,'report_folder':str(report_folder),
            'note':'Measured export checks only. Inspect the sheets and watch/listen at playback speed.'}
