// Reusable overlays for any footage. All animation is a pure function of time.
// Pass trusted editorial text (these helpers, like the existing library, accept HTML).
function overlayCard(o) {
  const x=o.x??90, y=o.y??360, width=o.width??560, a=o.a, b=o.b;
  const accent=o.accent||ACC;
  const inner=`<div style="font-size:30px;letter-spacing:3px;color:${accent};font-weight:800;text-transform:uppercase">${o.eyebrow||''}</div><div style="font-size:${o.fs||62}px;line-height:1.15;font-weight:900;color:#fff;margin-top:10px">${o.title||''}</div><div style="font-size:34px;line-height:1.3;font-weight:500;color:#fff;margin-top:14px">${o.body||''}</div>`;
  return add(inner,`left:${x}px;top:${y}px;width:${width}px;box-sizing:border-box;will-change:transform,opacity;font-family:var(--font);direction:var(--dir);${TH.cardCSS?TH.cardCSS(PAL):`background:${INK}eb;border-left:10px solid ${accent};padding:24px;`}`,(t,e)=>{
    if(!within(t,a,b))return false;
    const [op,dy]=pres(t,a,b,.5,.3,38);e.style.opacity=op;e.style.transform=`translateY(${dy}px)`;
  });
}
function quoteCard(o){return overlayCard({...o,eyebrow:o.eyebrow||'QUOTE',title:'“'+o.title+'”'});}
function statCard(o){return overlayCard({...o,eyebrow:o.eyebrow||'BY THE NUMBERS',title:o.value,body:o.label});}
function chatCard(o){return overlayCard({...o,eyebrow:o.name||'MESSAGE',title:o.message});}
function progressBar(o){
  const x=o.x??140,y=o.y??1120,w=o.width??800;
  return add(`<div class="ku" style="color:#fff;font-size:38px;font-weight:800;text-shadow:0 2px 12px #000">${o.label||''}</div><div style="height:18px;background:#0008;border-radius:20px;overflow:hidden;margin-top:12px"><div class="bar" style="height:100%;width:100%;background:${ACC};transform-origin:${LTR?'left':'right'}"></div></div>`,`left:${x}px;top:${y}px;width:${w}px`,(t,e)=>{
    if(!within(t,o.a,o.b))return false;
    e.style.opacity=pres(t,o.a,o.b,.3,.25,0)[0];e.querySelector('.bar').style.transform=`scaleX(${clamp((t-o.a)/(o.b-o.a))})`;
  });
}
