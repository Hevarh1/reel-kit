"""Every choosable animation and style, in one list shared by the gallery, CLI and MCP server."""
from functools import lru_cache
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
MOTION = HERE.parent
ROOT = MOTION.parents[1]
for _folder in (MOTION, ROOT / 'workflows/general'):
    if str(_folder) not in sys.path:
        sys.path.append(str(_folder))

import library  # noqa: E402

CATEGORY_GROUPS = {
    'type': 'Text & type', 'turn': 'Transitions', 'fx': 'Effects', 'camera': 'Camera', 'ui': 'UI & product',
    'object': 'Objects & 3D', 'host': 'Hosts', 'ground': 'Backgrounds', 'design': 'Design layouts', 'film': 'Full films',
}
GROUPS = ['Full films', 'Text & type', 'Transitions', 'Effects', 'Camera', 'UI & product', 'Objects & 3D', 'Hosts', 'Backgrounds',
          'Design layouts', 'Design styles', 'Scene building', 'Footage looks', 'Visual beats', 'Overlay themes', 'Caption styles',
          'Production tools']

TECH = [
    ('Three.js / WebGL', r"from ['\"]three['\"]|@react-three|@remotion/three|ThreeCanvas"),
    ('Custom shader', r'fragmentShader|shaderMaterial|gl_FragColor'),
    ('Canvas 2D', r'getContext\(|<canvas|<Canvas2D'),
    ('SVG', r'<svg|<path|<circle'),
    ('CSS 3D', r'perspective|rotateX|rotateY|preserve-3d'),
    ('Blur & focus', r'blur\('),
    ('Masks & clipping', r'clipPath|maskImage|WebkitMask|<mask'),
    ('Spring physics', r'spring\('),
    ('Noise', r'noise[23]D|@remotion/noise'),
    ('Motion blur', r'CameraMotionBlur|@remotion/motion-blur|<Trail'),
    ('Keyframed easing', r'interpolate\(|Easing\.'),
    ('Images', r'<Img |staticFile\('),
]


@lru_cache(maxsize=None)
def detect(source):
    path = ROOT / source
    code = path.read_text(encoding='utf-8') if path.is_file() else ''
    return tuple(label for label, pattern in TECH if re.search(pattern, code))


def item(identifier, title, group, summary, *, how, tech=(), use='', caution='', usage='', source='', preview=True,
         vertical=False, keywords=''):
    return {'id': identifier, 'title': title, 'group': group, 'summary': summary, 'how': how, 'tech': list(tech), 'use': use,
            'caution': caution, 'usage': usage, 'source': source, 'preview': identifier if preview is True else preview or None,
            'vertical': vertical, 'keywords': keywords}


def library_items():
    for entry in library.catalog_entries():
        source = entry['source']
        tech = ['Remotion', *detect(source)]
        module = source.split('src/kit/', 1)[1].rsplit('.', 1)[0]
        caution = entry.get('caution', '')
        if entry.get('joined_script') == 'adapt_required':
            caution = (caution + ' Splits letters: adapt before using Kurdish or Arabic.').strip()
        yield item(entry['name'], entry['name'], CATEGORY_GROUPS[entry['category']], entry['summary'],
                   how=f"A Remotion component driven only by the frame number, {entry.get('frames', '?')} frames at 30 fps. Uses "
                       + (', '.join(tech[1:]).lower() or 'plain HTML and CSS') + '.',
                   tech=tech, use=entry.get('use', ''), caution=caution,
                   usage=f"import {{{entry['name']}}} from '../../kit/{module}';", source=source,
                   keywords=' '.join(entry.get('purpose', []) + entry.get('subject', []) + entry.get('mood', [])))


def atlas_items():
    for entry in library.atlas_entries():
        yield item(entry['name'], entry['name'], CATEGORY_GROUPS[entry['category']], entry['summary'], how=entry['how'],
                   tech=['Remotion', 'Atlas', *detect(entry['source'])], use=entry['use'], usage=entry['usage'], source=entry['source'],
                   keywords=entry['tags'] + ' atlas stripe commercial')


def signal_items():
    for entry in library.signal_entries():
        yield item(entry['name'], entry['name'], CATEGORY_GROUPS[entry['category']], entry['summary'], how=entry['how'],
                   tech=['Remotion', *entry['tech']], use=entry['use'], caution=entry['caution'], usage=entry['usage'], source=entry['source'],
                   keywords=entry['tags'] + ' signals')


def adapter_items():
    for motion, text in [('rise', 'Lines lift into place as they fade in.'), ('focus', 'Lines resolve from a soft blur.'),
                         ('reveal', 'A wipe uncovers the line in reading direction, right to left for Kurdish.'),
                         ('scale', 'Lines settle from slightly small to full size.')]:
        yield item('text-' + motion, f'ReelText · {motion}', 'Text & type', text,
                   how='Animates each shaped line as one piece, so Kurdish and Arabic letters stay joined.',
                   tech=['Remotion', 'CSS', 'Bilingual'], use='Any headline or label in English or Kurdish.',
                   usage=f'<ReelText text="…" motion="{motion}" />', source='workflows/motion/ReelText.tsx',
                   keywords='kurdish sorani arabic rtl text style')
    recipe = 'workflows/motion/recipes/'
    for kind, text in [('assembly', 'Parts fly in and build an object that keeps working.'), ('flow', 'Deforming ribbons of flowing lines.'),
                       ('terrain', 'A moving landscape of layered ridges.'), ('network', 'A network that grows node by node.')]:
        yield item('active-' + kind, f'ActiveScene · {kind}', 'Scene building', text,
                   how='Original evolving artwork drawn from the frame number, so the subject keeps changing inside the shot.',
                   tech=['Remotion', *detect(recipe + 'ActiveScene.tsx')], use='Living material for a scene that would otherwise sit still.',
                   usage=f'<ActiveScene kind="{kind}" />', source=recipe + 'ActiveScene.tsx')
    for name, group, text, how, use, file, usage in [
        ('SceneFrame', 'Scene building', 'Live scenes inside panels, each with its own canvas size and clock.',
         'Gives children local dimensions and time, then scales them into the panel without freezing them.',
         'Split screens, device mockups and galleries that stay alive.', 'SceneFrame.tsx', '<SceneFrame width={520} height={680}>…</SceneFrame>'),
        ('MorphSurface', 'Objects & 3D', 'A 3D surface that changes shape, here a sphere becoming a vessel.',
         'Rebuilds Three.js geometry, normals and bounds from your sampler on every frame.',
         'Product, material or object transformations.', 'MorphSurface.ts', 'useMorphSurface((u, v) => point(u, v), [frame])'),
        ('CinematicSequence', 'Transitions', 'Connected shots through an iris, a dive or a whip, without clocks restarting.',
         'Sequences live shots and wraps each handoff in a library transition with a stable local clock.',
         'Multi-shot brand films.', 'CinematicSequence.tsx', '<CinematicSequence shots={shots} />'),
        ('CinematicWorld', 'Backgrounds', 'A dimensional dark world with depth and travelling light.',
         'Layered gradients and geometry moving at different depths.', 'Original scenery behind a headline.',
         'CinematicWorld.tsx', '<CinematicWorld />'),
    ]:
        yield item(name, name, group, text, how=how, tech=['Remotion', *detect(recipe + file)], use=use, usage=usage, source=recipe + file)


def treatment_items():
    for key, value in library.TREATMENTS.items():
        yield item('style-' + key, value['name'], 'Design styles', value['description'],
                   how='A whole-film direction: palette ' + ', '.join(value['palette']) + ', pacing and a set of suggested moves.',
                   tech=['Palette', 'Art direction'], usage=f"direct_motion_brief(brief, treatment='{key}')",
                   source='workflows/motion/library.py', keywords='design style palette look ' + value['search'])


STUDIO_TRANSITIONS = {'cut': 'Hard cut', 'resolution': 'ResolutionCut', 'matte': 'AdvancingMatte', 'seam': 'OpenSeam', 'bands': 'MovingBands',
                      'ink': 'InkTransfer', 'focus': 'Focus', 'passing': 'PassingImages', 'light': 'ContactLight'}
STUDIO_GROUPS = {'SharedText': 'Text & type', 'InkFlow': 'Text & type', 'WordMotion': 'Text & type', 'PixelPass': 'Effects',
                 'ContourMotion': 'Effects', 'Imprint': 'Effects', 'CameraRegistration': 'Camera', 'SoundDrivenMotion': 'Effects',
                 'RecordLoop': 'Objects & 3D'}


def studio_items():
    summaries = {name: (source, summary, tags) for name, source, summary, tags in library.STUDIO}
    common = ['Python', 'Skia']
    for key, name in STUDIO_TRANSITIONS.items():
        source, summary, tags = summaries.get(name, ('cut', 'The incoming scene replaces the outgoing one on a single frame.', 'cut'))
        yield item('studio-' + key, name, 'Transitions', summary,
                   how='Cinetic Studio compositor on real shaped ink; chosen per scene in a JSON plan, no code needed.',
                   tech=common + ['Studio'], usage=f'"transition": "{key}"', source='workflows/motion/studio.py', keywords=tags + ' studio')
    for name, (module, summary, tags) in summaries.items():
        if name in STUDIO_GROUPS:
            source = ('vendor/cinetic/examples/loop/artwork.py' if name == 'RecordLoop'
                      else f"vendor/cinetic/skills/cinetic-studio/scripts/{module.split('.')[0]}.py")
            yield item('studio-' + name, name, STUDIO_GROUPS[name], summary,
                       how=f'Cinetic Studio technique ({module}) rendered frame by frame in Python.',
                       tech=common + ['Studio'], usage=module, source=source, keywords=tags + ' studio')
        elif name not in STUDIO_TRANSITIONS.values():
            yield item('tool-' + name, name, 'Production tools', summary, how=f'A Cinetic Studio tool ({module}); it has no visual style of its own.',
                       tech=['Python'], usage=module, source='vendor/cinetic', preview=False, keywords=tags)
    yield item('tool-ContentMotionReview', 'ContentMotionReview', 'Production tools',
               'Measures whether the content inside a scene actually moves.', how='Compares pixels in fixed regions of a locked-camera proof.',
               tech=['Python', 'FFmpeg'], usage='review_content_motion(path, regions)', source='workflows/motion/content_motion.py', preview=False)


THEMES = {
    'flow': 'Soft paper panels, drawn lines, text straight on the wall.', 'night': 'Dark panels, neon accents and glow.',
    'punch': 'White panels, heavy type and a highlighter box.', 'editorial': 'Warm paper with a serif voice and side rules.',
    'broadcast': 'Newsroom blocks in navy and red.', 'creator': 'Bold pink and yellow creator style.',
    'cyber': 'Cyan and magenta glow with monospace type.', 'terminal': 'Green console cards over dotted panels.',
    'scrapbook': 'Ticket-edged notes and warm paper.', 'luxury': 'Charcoal and gold with serif type.',
    'sport': 'Acid yellow, stripes and italic capitals.', 'education': 'Friendly blue rounded cards.',
    'wellness': 'Calm sage and sand.', 'comic': 'Red and yellow halftone energy.', 'monochrome': 'Black and white with outline cards.',
}
BEATS = {
    'kinetic': 'A huge uppercase headline with a coloured drop.', 'orbit': 'Orbit rings and a moving dot around the title.',
    'diagram': 'A path draws itself between points.', 'editorial': 'A large numeral with an italic magazine headline.',
    'broadcast': 'A live-news lower banner.', 'scrapbook': 'A taped paper note.', 'terminal': 'A console window types the line.',
    'comic': 'A bursting comic headline.', 'spotlight': 'A ring darkens everything except the subject.',
    'stack': 'Stacked cards build the point.',
}


def footage_items():
    from looks import LOOKS
    from render import STYLES
    for name, value in LOOKS.items():
        yield item('look-' + name, name.title(), 'Footage looks', value['description'],
                   how=f"FFmpeg colour grade, framing and fades applied to your own clips; default captions: {value['caption']}.",
                   tech=['FFmpeg'], use='Restyle a reel made from your footage.', usage=f'"look": "{name}"',
                   source='workflows/general/looks.py', vertical=True, keywords='grade filter reel footage')
    for name, (font, size, _, _, bold, *_rest) in STYLES.items():
        yield item('caption-' + name, name.title(), 'Caption styles', f"{font}{' bold' if bold else ''}, size {size} SRT captions.",
                   how='Converts your SRT into styled ASS subtitles and burns them with libass, which shapes Kurdish correctly.',
                   tech=['FFmpeg', 'libass', 'Bilingual'], usage=f'--style {name}', source='workflows/general/render.py',
                   keywords='subtitle caption text style kurdish',
                   caution='Courier New shows Kurdish and Arabic letters unjoined; pick another style for them.' if name == 'typewriter' else '')
    for name, text in BEATS.items():
        yield item('beat-' + name, name.title(), 'Visual beats', text,
                   how='An HTML/CSS scene rendered in Chrome with transparency and composited over your footage for a set time.',
                   tech=['HTML/CSS', 'SVG', 'FFmpeg'], usage=f'"visual_beats": [{{"kind": "{name}", "a": 1, "b": 3, "title": "…"}}]',
                   source='graphics/visual-beats.js', vertical=True, keywords='overlay animation title talking head')
    for name, text in THEMES.items():
        yield item('theme-' + name, name.title(), 'Overlay themes', text,
                   how='A theme for the talking-head overlay toolkit: panels, cards, captions and accent colours.',
                   tech=['HTML/CSS', 'SVG', 'Three.js optional'], usage=f"const THEME='{name}';", source='graphics/themes.js',
                   vertical=True, keywords='design style overlay talking head')


def items():
    found = [*atlas_items(), *signal_items(), *library_items(), *adapter_items(), *studio_items(), *treatment_items(), *footage_items()]
    return sorted(found, key=lambda i: GROUPS.index(i['group']))


def resolve(picks):
    """Return the chosen items in the requested order; unknown ids are an error."""
    known = {i['id']: i for i in items()}
    unknown = [p for p in picks if p not in known]
    if unknown:
        raise ValueError('Unknown pick: ' + ', '.join(unknown) + '. Browse the gallery or call browse_styles for ids.')
    return [known[p] for p in dict.fromkeys(picks)]


def browse(query='', group=None, limit=30):
    if group and group.lower() not in (g.lower() for g in GROUPS):
        raise ValueError('Unknown group. Choose from: ' + ', '.join(GROUPS))
    words = query.lower().split()
    matches = []
    for entry in items():
        if group and entry['group'].lower() != group.lower():
            continue
        haystack = ' '.join([entry['id'], entry['title'], entry['group'], entry['summary'], entry['how'], entry['use'],
                             entry['keywords'], *entry['tech']]).lower()
        score = sum(word in haystack for word in words)
        if not words or score:
            matches.append((score, entry))
    matches.sort(key=lambda pair: -pair[0])
    limit = max(1, min(int(limit), 100))
    return {'total': len(matches), 'groups': GROUPS,
            'matches': [{**{k: e[k] for k in ('id', 'title', 'group', 'summary', 'tech', 'usage', 'source')},
                         'preview': f"docs/gallery/clips/{e['preview']}.mp4" if e['preview'] else None} for _, e in matches[:limit]],
            'gallery': 'docs/gallery/index.html',
            'next': 'Show the user the preview files or gallery, then pass chosen ids as picks to start_motion_film.'}
