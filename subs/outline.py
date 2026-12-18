"""Transcript -> a numbered outline for planning graphics (which line gets which visual) before you touch timeline.js.
   python3 outline.py transcript.json [--pause 0.5] [--beat 4]
   Input: the same word-level JSON as chunks.py. Prints one row per sentence with its time span and hints:
     LIST   three or more short items in a row, or a number word: a split-screen `steps`/`panelHeadline` candidate
     NUM    contains a digit: a `bigWord` or `stepMarker` candidate
     PAUSE  a pause of --pause seconds or more follows: a natural jump-cut / zoom-change point
     HOOK   the first line, CTA the last line
   and a list of stretches longer than --beat seconds with no sentence break, where a visual beat is missing.
   It only reads the transcript: the choices stay yours (and the user's)."""
import json,re,argparse
ap=argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--pause',type=float,default=.5); ap.add_argument('--beat',type=float,default=4.0)
a=ap.parse_args(); J=json.load(open(a.src,encoding='utf-8'))
raw=[w for s in J['segments'] for w in s['words']] if 'segments' in J else J['words']
g=lambda w,*ks: next(w[k] for k in ks if k in w)
W=[(g(w,'text','word').strip(),float(g(w,'start_time','start')),float(g(w,'end_time','end'))) for w in raw if g(w,'text','word').strip()]
S=[];cur=[]
for i,(t,s,e) in enumerate(W):
    cur.append((t,s,e)); gap=(W[i+1][1]-e) if i+1<len(W) else 99
    if re.search(r'[.!?؟…]$',t) or gap>=a.pause*1.6: S.append(cur); cur=[]
if cur: S.append(cur)
mm=lambda x:f'{int(x//60)}:{x%60:04.1f}'
print(f'{"#":>3} {"time":<13} {"dur":>5}  text')
last_visual=0.0
for n,s in enumerate(S,1):
    txt=' '.join(w[0] for w in s); t0,t1=s[0][1],s[-1][2]; nxt=S[n][0][1] if n<len(S) else None
    tags=[]
    commas=txt.count('،')+txt.count(',')
    if commas>=2 or re.search(r'\b(first|second|third|step|steps|one|two|three|four|five|1st|2nd)\b|سێ|چوار|پێنج|هەنگاو',txt,re.I): tags.append('LIST')
    if re.search(r'\d|[٠-٩]',txt): tags.append('NUM')
    if nxt is not None and nxt-t1>=a.pause: tags.append(f'PAUSE {nxt-t1:.1f}s')
    if n==1: tags.append('HOOK')
    if n==len(S): tags.append('CTA')
    print(f'{n:>3} {mm(t0)}-{mm(t1):<6} {t1-t0:5.1f}  {txt}   [{" ".join(tags)}]' if tags else f'{n:>3} {mm(t0)}-{mm(t1):<6} {t1-t0:5.1f}  {txt}')
long=[(s[0][1],s[-1][2],n) for n,s in enumerate(S,1) if s[-1][2]-s[0][1]>a.beat]
if long: print('\nlong lines with no break (add a visual beat inside):',', '.join(f'#{n} {mm(x)}-{mm(y)}' for x,y,n in long))
print(f'\n{len(S)} lines, {W[-1][2]:.1f} s. Aim for a visual change every 2 to 4 s, varied; never the same device twice in a row.')
