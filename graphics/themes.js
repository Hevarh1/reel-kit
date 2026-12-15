// Original overlay themes, usable over any video. Loaded before lib.js.
// Each theme defines panels, caption emphasis, and the treatment for wall callouts.
function overlayTheme(accent, accent2, ink, paper, options={}) {
  const dark=!!options.dark, card=options.card || 'none';
  return {
    palette:{accent,accent2,ink,paper}, darkPanel:dark, cards:card!=='none',
    glow:!!options.glow, capHL:options.highlight || 'color',
    panelBg:p=>options.panel==='stripes'
      ? `repeating-linear-gradient(135deg,${p.paper} 0 34px,${p.accent}33 34px 38px)`
      : options.panel==='dots'
      ? `radial-gradient(${p.accent}55 2px,transparent 3px) 0 0 / 30px 30px,${p.paper}`
      : `linear-gradient(145deg,${p.paper},${dark?p.ink:'#ffffff'})`,
    takeBg:dark ? `linear-gradient(135deg,${paper},${ink})` : ink,
    cardCSS:(p)=>({
      solid:`background:${p.ink}ed;border-radius:12px;padding:18px;box-shadow:8px 8px 0 ${p.accent};`,
      outline:`background:${p.ink}d9;border:4px solid ${p.accent};border-radius:4px;padding:18px;`,
      rounded:`background:${p.ink}e8;border-radius:48px;padding:20px;box-shadow:0 12px 40px #0006;`,
      ticket:`background:${p.ink}ed;border:3px dashed ${p.accent};border-radius:8px;padding:18px;`,
      glow:`background:${p.ink}e8;border:3px solid ${p.accent};border-radius:18px;padding:18px;box-shadow:0 0 28px ${p.accent}99;`,
      editorial:`background:${p.ink}e8;border-left:12px solid ${p.accent};padding:18px;`,
      none:''
    })[card],
    captionCSS:options.caption || ''
  };
}
const EXTRA_THEMES={
 editorial:overlayTheme('#DA4B38','#FFE3B4','#2B211E','#F4E8D6',{card:'editorial',caption:'font-family:Georgia,serif;letter-spacing:.01em;'}),
 broadcast:overlayTheme('#F13B42','#FFFFFF','#132139','#E9F0F5',{card:'solid',highlight:'box',caption:'font-family:Inter,sans-serif;text-transform:uppercase;'}),
 creator:overlayTheme('#FF3864','#FFD83D','#201728','#FFF3ED',{card:'solid',highlight:'box',caption:'font-weight:900;letter-spacing:-2px;'}),
 cyber:overlayTheme('#39F4E8','#FA3CE1','#100E2A','#16163A',{dark:true,card:'glow',glow:true,highlight:'glow',panel:'stripes',caption:'font-family:JetBrains Mono,monospace;'}),
 terminal:overlayTheme('#7CFF8A','#C8FFBF','#101E18','#172B20',{dark:true,card:'outline',panel:'dots',caption:'font-family:JetBrains Mono,monospace;'}),
 scrapbook:overlayTheme('#D87C6B','#F5C95D','#49332C','#F4E9D8',{card:'ticket',highlight:'box',panel:'dots',caption:'font-family:Georgia,serif;'}),
 luxury:overlayTheme('#C9A45E','#F2D6A1','#181919','#282623',{dark:true,card:'outline',caption:'font-family:Georgia,serif;letter-spacing:2px;'}),
 sport:overlayTheme('#E7FF2F','#FFFFFF','#101010','#F0F0E8',{card:'solid',highlight:'box',panel:'stripes',caption:'font-style:italic;font-weight:900;text-transform:uppercase;'}),
 education:overlayTheme('#356BE8','#FFCF54','#1A2A51','#EEF4FF',{card:'rounded',highlight:'box',caption:'font-family:Inter,sans-serif;'}),
 wellness:overlayTheme('#5B997D','#E4CF9F','#28493B','#EDF4E9',{card:'rounded',caption:'font-family:Georgia,serif;'}),
 comic:overlayTheme('#F63351','#FFE14C','#181321','#FFF3CB',{card:'ticket',highlight:'box',panel:'dots',caption:'font-weight:900;text-transform:uppercase;'}),
 monochrome:overlayTheme('#FFFFFF','#E2E2E2','#111111','#E9E9E9',{card:'outline',caption:'font-weight:900;letter-spacing:2px;text-transform:uppercase;'})
};
