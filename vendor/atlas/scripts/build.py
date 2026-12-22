"""Build an offline playable animation. Python 3.9+ standard library."""
import argparse,base64,json,re
from pathlib import Path
A=Path(__file__).resolve().parents[1]/'assets'
parser=argparse.ArgumentParser()
parser.add_argument('--out',type=Path,default=Path('motion.html'))
parser.add_argument('--brief',type=Path,help='JSON overrides for assets/brief.json')
args=parser.parse_args()
def read(p):return p.read_text(encoding='utf-8-sig')
def inline(name):return base64.b64encode((A/name).read_bytes()).decode()
def js(obj):return json.dumps(obj).replace('<',r'\u003c')
b=json.loads(read(A/'brief.json'))
if args.brief:
 delta=json.loads(read(args.brief))
 if not isinstance(delta,dict) or set(delta)-set(b):parser.error('Use only keys listed in assets/brief.json')
 b.update(delta)
for key,limit in [('brand',14),('event',14),('date',9),('time',8),('city',16)]:
 if not isinstance(b[key],str) or not 1<=len(b[key].strip())<=limit:parser.error(f'{key} needs 1 to {limit} characters')
if type(b['unitPrice']) is not int or not 10<=b['unitPrice']<=49 or b['currency'] not in ('£','$','€'):parser.error('Two-digit template uses integer unitPrice 10–49 and £, $ or €')
for key in ('blue','lime','purple','mint','highlight','shade'):
 if not re.fullmatch('#[a-fA-F0-9]{6}',b[key]):parser.error('Expected six-digit hex color for '+key)
page='''<!doctype html><html lang=en><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>Atlas Motion</title>
<style>@font-face{font-family:I;src:url(data:font/woff2;base64,'''+inline('inter.woff2')+''');font-weight:100 900}
body{background:#111214;display:grid;place-content:center;min-height:100svh;margin:0;color:white;font:16px I,system-ui}
main{width:min(100vw,154svh,1600px)}canvas{display:block;width:100%;aspect-ratio:16/9;cursor:pointer}
footer{display:flex;align-items:center;gap:14px;padding:14px}button{padding:12px 18px;border:none;border-radius:99px;font:inherit;cursor:pointer}input{flex:1;min-width:60px;accent-color:#aaa5ff}output{font-variant-numeric:tabular-nums}</style>
<main><section></section><footer><button disabled>Loading…</button><input type=range min=0 max=12.48 value=0 step=.01 aria-label="Position"><output>0.0s</output></footer></main>
<audio preload="auto" src="data:audio/wav;base64,'''+inline('mix.wav')+'''"></audio>
<script>'''+read(A/'three.js')+'''
</script><script type="module">
const brief='''+js(b)+''',stripeSvg='''+js(read(A/'word.svg'))+''';
async function boot(){
'''+read(A/'motion.js')+'''
const play=document.querySelector('button'),track=document.querySelector('audio'),seek=document.querySelector('input'),time=document.querySelector('output')
document.querySelector('section').append(out)
function show(t){window.draw(t,false);seek.value=t;time.textContent=t.toFixed(1)+'s'}
let id
function update(){show(track.currentTime);if(!track.paused)id=requestAnimationFrame(update)}
function toggle(){if(track.paused){if(track.currentTime>=12.45)track.currentTime=0;track.play()}else track.pause()}
play.disabled=false;play.innerText="Play";play.onclick=out.onclick=toggle
track.onplay=()=>{play.innerText="Pause";cancelAnimationFrame(id);update()}
track.onpause=()=>{play.innerText="Play";cancelAnimationFrame(id)}
seek.oninput=()=>{track.pause();track.currentTime=Number(seek.value);show(track.currentTime)}
show(0);window.ready=true
}
boot().catch(e=>{document.querySelector('section').textContent="Use a WebGL2 browser with graphics enabled. "+e.message;console.error(e)})
</script></html>'''
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(page,encoding='utf8')
print(args.out)