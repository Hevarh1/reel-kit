// Self-contained animated visual beats for any video. Text is trusted HTML, as in lib.js.
// a/b are seconds; positioning fits inside the standard 1080x1920 composition.
const VISUAL_BEATS=['kinetic','orbit','diagram','editorial','broadcast','scrapbook','terminal','comic','spotlight','stack'];
function visualBeat(o){
  const kind=o.kind, a=o.a, b=o.b;
  if(!VISUAL_BEATS.includes(kind)) throw Error('Unknown visual beat: '+kind);
  if(!(Number.isFinite(a)&&Number.isFinite(b)&&b>a)) throw Error('visualBeat needs a valid a/b interval');
  const title=o.title||'A BIG IDEA', sub=o.subtitle||'', accent=o.accent||ACC, accent2=o.accent2||ACC2;
  const box=(content,css)=>`<div style="position:absolute;box-sizing:border-box;${css}">${content}</div>`;
  let html='';
  if(kind==='kinetic') html=box(title,`left:50px;top:300px;width:980px;font:900 128px/1.03 var(--font);color:white;text-transform:uppercase;text-shadow:8px 8px 0 ${accent};`)+box(sub,`left:68px;top:620px;font:700 38px var(--font);color:${accent2};`);
  if(kind==='orbit') html=`<svg viewBox="0 0 1080 860" style="position:absolute;top:180px;width:1080px;height:860px;overflow:visible"><ellipse cx="540" cy="430" rx="390" ry="240" fill="none" stroke="${accent}" stroke-width="5"/><ellipse cx="540" cy="430" rx="240" ry="390" transform="rotate(45 540 430)" fill="none" stroke="${accent2}" stroke-width="4"/><circle class="planet" cx="930" cy="430" r="25" fill="${accent2}"/></svg>`+box(title,`left:280px;top:510px;width:520px;text-align:center;color:white;font:800 76px/1.1 var(--font);text-shadow:0 5px 30px #000;`);
  if(kind==='diagram') html=`<svg viewBox="0 0 1080 780" style="position:absolute;top:220px;width:1080px;height:780px"><path class="path" d="M150 610 C240 520 290 560 380 460 S610 400 700 280 S850 240 940 120" fill="none" stroke="${accent}" stroke-width="12" stroke-linecap="round" stroke-dasharray="1100"/><circle cx="150" cy="610" r="35" fill="${accent2}"/><circle cx="700" cy="280" r="35" fill="${accent2}"/></svg>`+box(title,`left:120px;top:280px;width:600px;color:white;font:900 78px/1.08 var(--font);text-shadow:0 3px 20px #000;`)+box(sub,`left:640px;top:760px;color:white;font:700 38px var(--font);`);
  if(kind==='editorial') html=box('01',`left:65px;top:230px;font:400 230px/1 Georgia,serif;color:${accent};`)+box(title,`left:200px;top:405px;width:810px;color:#fff;font:italic 96px/1.05 Georgia,serif;text-shadow:0 5px 24px #000;`)+box(sub,`left:210px;top:710px;width:650px;border-top:4px solid ${accent};padding-top:20px;color:#fff;font:32px Georgia,serif;`);
  if(kind==='broadcast') html=box('LIVE',`left:80px;top:320px;background:${accent};padding:14px 35px;color:white;font:900 42px var(--font);`)+box(title,`left:80px;top:385px;width:920px;background:#10223df2;border-left:20px solid ${accent};padding:28px 35px;color:white;font:900 78px/1.05 var(--font);`)+box(sub,`left:80px;top:590px;width:920px;background:${accent};padding:15px 30px;color:white;font:700 34px var(--font);`);
  if(kind==='scrapbook') html=box('✦',`left:735px;top:200px;font:180px Georgia;color:${accent2};transform:rotate(18deg);`)+box(`<div style="font:italic 38px Georgia;color:#7c5546">NOTE TO SELF</div><div style="font:700 70px/1.1 Georgia;color:#352b27;margin-top:25px">${title}</div><div style="font:32px Georgia;color:#57413a;margin-top:18px">${sub}</div>`,`left:130px;top:340px;width:720px;min-height:300px;background:#fff4dc;padding:55px;box-shadow:14px 18px 0 #0004;transform:rotate(-5deg);`)+box('',`left:370px;top:310px;width:230px;height:60px;background:${accent2}bb;transform:rotate(7deg);`);
  if(kind==='terminal') html=box(`<div style="background:#253d32;padding:18px;color:#b1ffd0">● ● ● &nbsp; CONSOLE</div><div style="padding:35px;color:#b7ffcc"><div class="typed" style="display:inline-block;white-space:nowrap">&gt; ${title}</div><div style="font-size:32px;margin-top:25px">${sub}<span class="cursor">_</span></div></div>`,`left:70px;top:350px;width:940px;min-height:300px;background:#091710f2;border:4px solid ${accent};font:700 58px/1.3 'JetBrains Mono',monospace;box-shadow:14px 14px 0 #0009;`);
  if(kind==='comic') html=box('✦',`left:160px;top:210px;color:${accent2};font:450px/1 sans-serif;text-shadow:12px 12px 0 ${accent};transform:rotate(-14deg);`)+box(title,`left:130px;top:430px;width:820px;text-align:center;color:white;font:900 115px/1 var(--font);text-transform:uppercase;-webkit-text-stroke:5px #111;paint-order:stroke fill;text-shadow:10px 10px 0 ${accent};transform:rotate(-8deg);`)+box(sub,`left:260px;top:710px;background:#fff;padding:14px 24px;border:6px solid #111;font:900 36px var(--font);transform:rotate(3deg);`);
  if(kind==='spotlight') html=box('',`left:230px;top:270px;width:620px;height:620px;border:9px solid ${accent};border-radius:50%;box-shadow:0 0 0 900px #0009;`)+box(title,`left:220px;top:920px;width:640px;text-align:center;color:white;font:800 70px/1.1 var(--font);`)+box(sub,`left:220px;top:1080px;width:640px;text-align:center;color:${accent2};font:600 36px var(--font);`);
  if(kind==='stack') html=box('',`left:205px;top:315px;width:690px;height:330px;background:${accent};transform:rotate(6deg);`)+box('',`left:185px;top:330px;width:690px;height:330px;background:${accent2};transform:rotate(-4deg);`)+box(`<div style="font:900 70px/1.05 var(--font);color:#fff">${title}</div><div style="font:500 34px var(--font);color:#fff;margin-top:24px">${sub}</div>`,`left:175px;top:350px;width:690px;min-height:330px;padding:55px;background:#152031;box-shadow:0 18px 45px #0007;`);
  // Place important beat content within a conservative Reels-safe center area.
  // Decorative spotlights may intentionally extend outside this area.
  html=`<div style="position:absolute;left:90px;top:270px;width:1080px;height:1300px;transform:scale(.72);transform-origin:0 0">${html}</div>`;
  const e=add(html,'left:0;top:0;width:1080px;height:1920px;pointer-events:none;will-change:transform,opacity;direction:var(--dir)',(t,el)=>{
    if(!within(t,a,b)) return false;
    const p=tw(t,a,.65,E.expo), q=tw(t,b-.4,.4,E.inn);el.style.opacity=clamp((t-a)/.12)*(1-q);
    // Distinct entrances: slam, orbital zoom, draw-on, wipe, drop, type and stack.
    if(kind==='kinetic'||kind==='comic') el.style.transform=`translateX(${(1-p)*380-q*150}px) scale(${1.15-.15*p})`;
    else if(kind==='orbit'||kind==='spotlight') el.style.clipPath=`circle(${(35+75*p)*(1-q)}% at 50% 42%)`;
    else if(kind==='broadcast'||kind==='editorial') el.style.clipPath=`inset(0 ${100*(1-p)}% 0 0)`;
    else if(kind==='scrapbook'||kind==='stack') el.style.transform=`translateY(${(1-p)*-160+q*90}px) rotate(${(1-p)*5}deg)`;
    else el.style.transform=`translateY(${(1-p)*45-q*30}px)`;
    const path=el.querySelector('.path'); if(path)path.style.strokeDashoffset=1100*(1-tw(t,a,.95,E.sm));
    const planet=el.querySelector('.planet'); if(planet){const angle=(t-a)*1.3;planet.setAttribute('cx',540+390*Math.cos(angle));planet.setAttribute('cy',430+240*Math.sin(angle));}
    const typed=el.querySelector('.typed');if(typed)typed.style.clipPath=`inset(0 ${100*(1-tw(t,a,1.3,E.lin))}% 0 0)`;
    const cursor=el.querySelector('.cursor');if(cursor)cursor.style.opacity=Math.floor((t-a)*2)%2?'0':'1';
  });
  return e;
}
