"""Cinetic lettering adapter for Skia versions that omit empty glyph paths.

Keep one outline slot per shaped glyph, including spaces. Some Skia getPaths()
versions omit empty outlines; zipping that list to HarfBuzz positions shifts all
subsequent glyphs. getPath() preserves the association without changing upstream.
"""
from functools import lru_cache
from pathlib import Path
import unicodedata


def direction_of(text, direction='auto'):
    if direction not in ('auto','ltr','rtl'):
        raise ValueError('Direction must be auto, ltr or rtl.')
    if direction!='auto':return direction
    for char in text:
        bidi=unicodedata.bidirectional(char)
        if bidi in ('R','AL'):return 'rtl'
        if bidi=='L':return 'ltr'
    return 'ltr'


def has_joined_script(text):
    return any(unicodedata.bidirectional(c)=='AL' for c in text)


def visual_runs(text,direction='auto'):
    """Resolve UAX #9 levels, then shape logical runs (never reverse Arabic text)."""
    from bidi import algorithm as bidi
    if any(c in text for c in '\u2066\u2067\u2068\u2069'):
        raise ValueError('Explicit bidi isolate controls are not supported by the outline renderer; use the browser ReelText path for this text.')
    storage=bidi.get_empty_storage()
    base=direction_of(text,direction)
    storage['base_level']=1 if base=='rtl' else 0
    storage['base_dir']='R' if base=='rtl' else 'L'
    bidi.get_embedding_levels(text,storage)
    for i,char in enumerate(storage['chars']):char['index']=i
    bidi.explicit_embed_and_overrides(storage)
    bidi.resolve_weak_types(storage)
    bidi.resolve_neutral_types(storage,False)
    bidi.resolve_implicit_levels(storage,False)
    runs=[]
    for char in storage['chars']:
        if not runs or runs[-1]['level']!=char['level']:
            runs.append({'level':char['level'],'chars':[]})
        char['run']=len(runs)-1;runs[-1]['chars'].append(char)
    bidi.reorder_resolved_levels(storage,False)
    order=[]
    for char in storage['chars']:
        if char['run'] not in order:order.append(char['run'])
    output=[]
    for i in order:
        chars=runs[i]['chars'];members={c['index'] for c in chars}
        lo=min(members);hi=max(members)
        # UAX #9 removes BN controls for reordering, but Arabic shaping still
        # needs the original ZWNJ/ZWJ. Reinsert them in the logical shaping run.
        while lo>0 and text[lo-1] in '\u200c\u200d':lo-=1
        while hi+1<len(text) and text[hi+1] in '\u200c\u200d':hi+=1
        indices=[j for j in range(lo,hi+1) if j in members or text[j] in '\u200c\u200d']
        output.append((''.join(text[j] for j in indices),indices,'rtl' if runs[i]['level']%2 else 'ltr'))
    return output


def shape(file, text, axes=None, direction='auto', language='auto'):
    path=Path(file).resolve(strict=True);stamp=path.stat()
    return _shape(str(path),stamp.st_mtime_ns,stamp.st_size,text,tuple(sorted((axes or {}).items())),direction,language)


@lru_cache(maxsize=256)
def _shape(file,mtime,size,text,axes,direction,language):
    import skia as sk
    import uharfbuzz as hb
    import lettering
    if not text.strip() or text.splitlines()!=[text] or '\t' in text:
        raise ValueError('Shape one visible line at a time.')
    font,vector,em=lettering._instance(file,(mtime,size),axes)
    run=sk.Path();groups=[];pos=0
    for content,source_indices,run_direction in visual_runs(text,direction):
        buf=hb.Buffer();buf.add_str(content);buf.guess_segment_properties();buf.direction=run_direction
        if language!='auto':buf.language=language
        hb.shape(font,buf,{'kern':True,'liga':True})
        if any(g.codepoint==0 for g in buf.glyph_infos):raise ValueError('The selected font is missing a glyph in '+repr(text))
        indices=sorted({g.cluster for g in buf.glyph_infos})+[len(content)]
        ends=dict(zip(indices,indices[1:]));previous=None
        for glyph,offset in zip(buf.glyph_infos,buf.glyph_positions):
            start=source_indices[glyph.cluster]
            end=source_indices[ends[glyph.cluster]-1]+1
            if glyph.cluster!=previous:groups.append([start,end,pos,0,sk.Path()])
            path=vector.getPath(glyph.codepoint)
            if path is not None and not path.isEmpty():
                run.addPath(path,pos+offset.x_offset,-offset.y_offset)
                groups[-1][4].addPath(path,pos+offset.x_offset,-offset.y_offset)
            pos+=offset.x_advance;groups[-1][3]+=offset.x_advance;previous=glyph.cluster
    if run.isEmpty():raise ValueError('No visible outlines in text.')
    bounds=run.computeTightBounds()
    return lettering.Line(run,em,pos,(bounds.left(),bounds.top(),bounds.right(),bounds.bottom()),text,tuple(tuple(g) for g in groups))
