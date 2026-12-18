// 3D demo (English, 12 s). Copy this file and config.js into graphics/, then build the words from the showcase transcript:
//   python3 ../subs/chunks.py example/showcase/transcript.json work
//   python3 shot.py sheet_3d.jpg 1 3 5.5 7 8.6 10.5 11.6
// solid3d(T, geometry) and lights3d(T, scene) give your own geometry the design's look.
// Ready-made solids: kind is 'cube' | 'ico' | 'octa' | 'sphere' | 'torus' | 'knot'.
shape3d('knot',0.5,3.0,{side:'R',size:460});
shape3d('cube',4.9,6.15,{side:'R'});
shape3d('ico',6.2,7.45,{side:'L'});
shape3d('torus',7.5,9.35,{side:'R',spin:1.4});

// Your own scene: a ring of points that turns slowly. Everything is set from t and p alone.
scene3d({a:3.1,b:4.8,x:270,y:430,w:460,h:460,dist:7,
  setup:(T,scene,cam,rnd)=>{
    const n=420, pos=new Float32Array(n*3); for(let i=0;i<n;i++){ const ang=rnd()*Math.PI*2, r=1.6+rnd()*.5; pos[i*3]=Math.cos(ang)*r; pos[i*3+1]=(rnd()-.5)*.7; pos[i*3+2]=Math.sin(ang)*r; }
    const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(pos,3));
    const pts=new T.Points(g,new T.PointsMaterial({color:new T.Color(ACC2),size:.07})); scene.add(pts); return {pts}; },
  update:(t,p,s)=>{ s.pts.rotation.set(.9,p*.7,0); }});

// A 3D scene inside the full-screen takeover (always:true keeps it visible there).
word('Today','L',340,10.9,12.1);
scene3d({a:9.5,b:12.2,x:540,y:760,w:900,h:900,parent:TKC[0],always:true,dist:6.5,
  setup:(T,scene)=>{ const grp=solid3d(T,new T.TorusKnotGeometry(1,.32,220,24)); scene.add(grp); lights3d(T,scene); return {grp}; },
  update:(t,p,s)=>{ s.grp.rotation.set(.6+Math.sin(p)*.2,p*.8,0); }});
