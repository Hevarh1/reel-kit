"""Curated routing and searchable access to both Cinetic toolchains."""
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

STUDIO=[
    ('ResolutionCut','fx.coarse_cut','A sharp cut through a coarse image grid','pixel resolution reveal transition'),
    ('AdvancingMatte','fx.Front','Grow a selected shape into a new scene','selection mask reveal transition'),
    ('OpenSeam','fx.split','Open a measured gap into the next composition','split seam typography transition'),
    ('MovingBands','fx.bands','Carry rows of an image through a staggered cut','bands rows slide transition'),
    ('InkTransfer','fx.Transfer','Move actual shaped ink between two silhouettes','ink particles morph typography transformation'),
    ('Focus','fx.rack','Resolve a small shift and local softness','blur focus text reveal'),
    ('PassingImages','fx.stamp','Move real artwork with exposure and depth','images photo passing depth motion blur'),
    ('ContactLight','fx.spill','Light spreads from the point of contact','light glow contact transition'),
    ('SharedText','kinetic.SharedText','Hold shared shaped letters while neighboring words change','shared words replacement typography'),
    ('InkFlow','kinetic.InkFlow','Preserve holes and outlines during an ink exchange','ink shape morph typography'),
    ('PixelPass','kinetic.PixelPass','A local pixel treatment through actual shapes','pixel type mask reveal'),
    ('WordMotion','kinetic.Phrase','Animate already-shaped word groups in a phrase','word typography timing baseline'),
    ('ContourMotion','motion.contour','Pair contour landmarks for a meaningful morph','path contour transformation morph'),
    ('Imprint','motion.imprint','Pressure and contact determine a drawn mark','ink brush drawing print'),
    ('CameraRegistration','stage.Pose','Keep a detail registered through a camera handoff','camera zoom depth match transition'),
    ('SoundDrivenMotion','rhythm.pressure','Let an actual recording drive secondary movement','audio reactive music motion'),
    ('MusicArrangement','stage.music_cut','Arrange and duck a real recording to the film','music score sound duck arrangement'),
    ('ReferenceStudy','study.py','Study an opening or compare important native frames','reference timing compare review'),
    ('ListeningRoom','listen.py','Compare soundtracks and effects over the same picture','music listening sound compare'),
    ('PaceReview','tempo.py','Locate weak passages in the exported rough cut','pace edit review'),
    ('ExportReview','review.py','Inspect decoded frames, cadence, color and sound','quality check review'),
    ('RecordLoop','examples/loop','A seamless record-and-sleeve animation with editable cover art','loop seamless art object')
]

TREATMENTS={
    'cinematic':{'name':'Cinematic','palette':['#060b12','#a4ffe0','#f1f6f5','#575299'],'description':'Connected camera travel, dimensional surfaces, selective focus and strong scene handoffs. Keep joined type in a clear foreground reading plane. Adapt the world to the subject; do not repeat a portal in every film.','search':'FaceDive WhipGate DepthField RackFocus PullTilt GrowIris LightSweep'},
    'editorial':{'name':'Editorial','palette':['#faf9f6','#15171a','#315cce'],'description':'Clear shaped type, generous spacing, deliberate cuts and one visual argument.','search':'calm editorial line camera'},
    'ink':{'name':'Ink','palette':['#faf9f6','#154cf7','#ff5f19'],'description':'Material color, printed texture, anticipation, contact and shaped-ink transformations.','search':'ink morph print contact'},
    'product':{'name':'Product','palette':['#f5f7fa','#172034','#487af0'],'description':'One task, authentic UI state changes, close detail and a connected result.','search':'ui window control camera join'},
    'playful':{'name':'Playful','palette':['#f9ebda','#273344','#f26b3a'],'description':'Soft physical motion, changing scale, expressive objects and readable payoffs.','search':'playful object shape loop'},
    'atmospheric':{'name':'Atmospheric','palette':['#10131d','#ecedf5','#91b3ff'],'description':'Controlled depth, local focus, light and a restrained musical arc.','search':'depth focus light camera calm'},
    'explainer':{'name':'Explainer','palette':['#f2f5ed','#203b35','#b5dc62'],'description':'A clear question, moving evidence, comparisons, diagrams and a visual answer.','search':'build list control emphasis line'}
}


def output_language(brief, language='auto'):
    """Output-language requests outrank the language used to write the prompt."""
    from motion_text import has_joined_script
    if language not in ('auto','en','ckb','ar','fa','ku'):
        raise ValueError('Unsupported language.')
    if language != 'auto':
        return language
    requests=list(re.finditer(
        r'\b(?:in|language\s*[:=]?)\s+(Kurdish(?:\s+Sorani)?|Sorani|English)\b'
        r'|\b(Kurdish(?:\s+Sorani)?|Sorani|English)\s+(?:promo|video|film|reel|explainer|ad)\b'
        r'|بە\s*(?:زمانی\s*)?(کوردی|ئینگلیزی|ئینگلیزى)', brief, re.I))
    if requests:
        requested=next(v for v in requests[-1].groups() if v).lower()
        return 'en' if requested in ('english','ئینگلیزی','ئینگلیزى') else 'ckb'
    if re.search(r'\b(?:Kurdish|Sorani)\b', brief, re.I):
        return 'ckb'
    if re.search(r'\bEnglish\b', brief, re.I):
        return 'en'
    return 'ckb' if has_joined_script(brief) else 'en'


def recommended_treatment(brief):
    text=brief.lower()
    groups=[('cinematic',('cinematic','cinema','obsidian','سینەمایی','سینەما','سینەمائی')),
            ('ink',('ink','printed','چاپ','مەرەکەب')),
            ('explainer',('explain','explainer','ڕوون بکە','ڕوونکردنەوە')),
            ('playful',('playful','fun','یاری')),
            ('editorial',('editorial','minimal','minimalist','مینیمال')),
            ('product',('product demo','walkthrough','ڕووکاری')),
            ('atmospheric',('atmospheric','meditative','ئەتمۆسفێری'))]
    def matches(word):
        return bool(re.search(r'(?<![a-z])'+re.escape(word)+r'(?![a-z])',text)) if word.isascii() else word in text
    return next((name for name,words in groups if any(matches(w) for w in words)), 'cinematic')


def catalog_entries():
    return json.loads((HERE/'catalog.json').read_text())['entries']


def atlas_entries():
    data=json.loads((HERE/'atlas_catalog.json').read_text())
    return [{**entry,'engine':'remotion','source':'workflows/motion/recipes/atlas/'+entry['file'],
             'import':"import {"+entry['name']+"} from '../../reel-kit/atlas';",'collection':'atlas',
             'joined_script':'preserve_shaped_runs'} for entry in data['entries']]


def signal_entries():
    data=json.loads((HERE/'signals_catalog.json').read_text())
    return [{**entry,'engine':'remotion','source':'workflows/motion/recipes/signals/'+entry['file'],
             'import':"import {"+entry['name']+"} from '../../reel-kit/signals';",'collection':'signals'} for entry in data['entries']]


def entries():
    data=catalog_entries()
    evidence=json.loads((HERE/'verification.json').read_text()) if (HERE/'verification.json').exists() else {}
    for entry in data:
        if entry['name'] in evidence.get('components',{}):
            entry['reel_kit_verification']=evidence['components'][entry['name']]
    helpers=[{'name':name,'category':'authoring','engine':'reel-kit','summary':summary,'tags':tags,'source':source,'joined_script':'preserve_shaped_runs'} for name,summary,tags,source in [
        ('ActiveScene','Original evolving artwork: assembly, deforming flow/terrain and growing networks. Optional material for an authored scene.','subject build transform object state internal motion live artwork','workflows/motion/recipes/ActiveScene.tsx'),
        ('SceneFrame','Embed a live scene with local canvas dimensions and time; contain or cover without freezing its children.','nested scene frame camera canvas internal motion live local timeline','workflows/motion/recipes/SceneFrame.tsx'),
        ('MorphSurface','Subject-independent parametric 3D surfaces with fresh geometry, normals and visibility bounds for each frame.','subject product transform morph geometry deformation mesh shape','workflows/motion/recipes/MorphSurface.ts'),
        ('CinematicSequence','Connected cinematic shots with stable local clocks through iris, polygon and whip handoffs.','cinematic transition live scene camera handoff clock timeline','workflows/motion/recipes/CinematicSequence.tsx'),
        ('ContentMotionReview','Measure changing pixels inside selected fixed regions of a locked-camera proof; inspect subject action as well.','review static inside content subject motion proof','workflows/motion/content_motion.py')]]
    return data+atlas_entries()+signal_entries()+helpers+[{'name':name,'category':'studio','engine':'studio','summary':summary,'tags':tags,
                 'source':('vendor/cinetic/'+api if api.startswith('examples/') else 'vendor/cinetic/skills/cinetic-studio/scripts/'+api.split('.')[0]+'.py'),
                 'api':api,'reel_kit_verification':evidence.get('studio',{}).get(name,{}),'joined_script':'shape_before_effect','audit':'Use motion_text for shaping; preserve joined glyphs before masks or transformations.'}
                for name,api,summary,tags in STUDIO]


def search(query='',category=None,language='auto',limit=12):
    if not isinstance(query,str) or len(query)>2000:raise ValueError('Use a search query up to 2000 characters.')
    if not isinstance(limit,int) or not 1<=limit<=50:raise ValueError('Use a result limit of 1–50.')
    all_entries=entries();counts={}
    for e in all_entries:counts[e['category']]=counts.get(e['category'],0)+1
    if category is not None and category not in counts:raise ValueError('Unknown motion category.')
    terms=re.findall(r'[\w]+',query.lower())
    aliases={'دەق':'type','جووڵە':'motion','گۆڕین':'transition','وێنە':'photo','ئارام':'calm','ڕووناکی':'light','ڕەنگ':'palette'}
    terms=[aliases.get(t,t) for t in terms]
    ranked=[]
    for e in all_entries:
        if category and e['category']!=category:continue
        hay=' '.join(str(e.get(k,'')) for k in ('name','summary','use','purpose','subject','mood','tags')).lower()
        score=sum(3 if term in e['name'].lower() else 1 for term in terms if term in hay)
        if terms and not score:continue
        if language in ('ckb','ar','fa') and e['joined_script']=='adapt_required':score-=.2
        ranked.append((score,e))
    ranked.sort(key=lambda v:-v[0])
    return {'total_available':len(all_entries),'categories':counts,'matches':[e for _,e in ranked[:limit]],
            'language':language,'note':'Catalog entries are creative building blocks, not automatic quality guarantees. Remotion projects include Reel Kit joined-script overlays; upstream cautions remain visible. Verification covers sampled fixtures with Inter/Vazirmatn, not every prop, font or future film. Studio helpers work in custom Python source.'}


def brief_packet(brief,language='auto',treatment='auto'):
    if not isinstance(brief,str) or not brief.strip() or len(brief)>20000:raise ValueError('Provide a brief of 1–20000 characters.')
    from brand_direction import packet as brand_packet
    language=output_language(brief,language)
    if treatment!='auto' and treatment not in TREATMENTS:raise ValueError('Unknown treatment.')
    selected=recommended_treatment(brief) if treatment=='auto' else treatment
    # Suggestions only; the assistant must interpret the actual brief and choose.
    return {'brief':brief,'language':language,'font':'Vazirmatn' if language in ('ckb','ar','fa') else 'Inter',
            'direction':'rtl' if language in ('ckb','ar','fa') else 'ltr',
            'defaults':{'width':1080,'height':1920,'fps':60,'duration':'Choose the shortest duration that proves the idea.'},
            'treatments':TREATMENTS if treatment=='auto' else {treatment:TREATMENTS[treatment]},
            'recommended_treatment':selected,
            'brand_direction':brand_packet(brief,language),
            'motion_standard':{
                'guide':'LIVING-CINEMA.md',
                'reference':'Film Foundry: stable scene clocks, evolving subjects, matched transitions and decoded review; create a new style and story for each brief.',
                'plan':['visible words and reading windows','subject action and consequence','internal event times','camera and matching handoff geometry','sound contacts'],
                'proof':['hardest handoff in motion','held-scene content with camera locked','actual Kurdish/English copy','decoded final and mastered soundtrack'],
                'delivery':['playable MP4','editable source','credits','honest visual and sound review status']},
            'tools':search(TREATMENTS[selected]['search'],language=language,limit=12),
            'subject_tools':search('build transform object state',language=language,limit=8),
            'motion_layers':{
                'subject':'What acts, deforms, assembles or changes state inside each shot? Name the consequence.',
                'internal_timeline':'Plan meaningful internal development through held scenes; allow deliberate still reading windows. Honor the brief rather than adding constant decoration.',
                'camera':'Support the subject. Moving a container or camera alone does not make its contents develop.',
                'handoff':'Carry a real object, shape or consequence into the next scene.',
                'proof':'Review a locked-camera version with fixed frames. Measure content regions with review_content_motion and inspect the actual changing subject.'},
            'constraints':'Honor detailed direction, supplied assets, timing, brand and requested review stages. These recommendations are defaults, not overrides.',
            'steps':['Write the promise and three distinct openings; choose the clearest.','Select one treatment and a connected transformation from the catalog.','Write the timed words, beats, handoffs and sound contacts.','Build the hardest two seconds and inspect actual frames, including Kurdish shaping.','Render, compare the weak passage, polish and check the encoded export.'],
            'contract':'The user supplies the idea. The assistant chooses typography, palette, timing, devices and renderer. Never ask the user to specify API names or substitute the brief into the Jump sample.'}
