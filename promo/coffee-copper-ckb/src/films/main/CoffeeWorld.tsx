/** Original modeled coffee film. Geometry and motion are deterministic functions of frame. */
import React,{useMemo,useLayoutEffect} from 'react';
import * as THREE from 'three';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {useCurrentFrame} from 'remotion';
const copper='#bc7847',cream='#eee0c5';
const sat=(v:number)=>Math.max(0,Math.min(1,v));
const smooth=(f:number,a:number,d:number)=>{const x=sat((f-a)/d);return x*x*(3-2*x);};
const lerp=(a:number,b:number,t:number)=>a+(b-a)*t;
const R=8,C=12,N=R*C;
const shell=(y:number)=>.66+.29*Math.pow(sat((y+.78)/1.7),.6);
const baseGrid=()=>{const U=18,V=12,vertices=[],indices=[];for(let j=0;j<=V;j++)for(let i=0;i<=U;i++)vertices.push(0,0,0);for(let j=0;j<V;j++)for(let i=0;i<U;i++){const a=j*(U+1)+i,b=a+1,c=a+U+1,d=c+1;indices.push(a,b,c,b,d,c);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));g.setIndex(indices);return g;};
const BeanPatch:React.FC<{id:number;f:number}>=({id,f})=>{
 const groove=useMemo(()=>new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({length:17},(_,i)=>{const y=-.19+i/16*.38;return new THREE.Vector3(Math.sin(i/16*Math.PI*2)*.012,y,Math.sqrt(Math.max(0,1-(y/.215)**2))*.105-.012);})),24,.010,6,false),[]);const row=Math.floor(id/C),col=id%C;
 const settle=smooth(f,165,240),m=smooth(f,415+row*9,210),t=f/60;
 const angle=col/C*Math.PI*2+.1,yy=-.78+(row+.5)/R*1.7;
 const initial=new THREE.Vector3(Math.sin(id*2.399+t*.55)*(1.8+id%5*.22),Math.cos(id*.73+t*.8)*1.5+.55,Math.cos(id*2.399+t*.55)*(1.7+id%4*.18));
 if(id===0)initial.set(.06+Math.sin(t)*.06,.5+Math.cos(t)*.06,1.3);
 const target=new THREE.Vector3(Math.sin(angle)*shell(yy),yy,Math.cos(angle)*shell(yy));
 const center=initial.clone().lerp(target,settle),hero=id===0?lerp(4,1,smooth(f,100,150)):1;
 const rotation=new THREE.Euler((t*.7+id*.4)*(1-m),(t*.5+id*.7)*(1-m),(Math.sin(t+id)*.7)*(1-m));
 const geometry=useMemo(()=>{
  const geometry=baseGrid();const pos=geometry.getAttribute('position') as THREE.BufferAttribute;let k=0;
  for(let j=0;j<=12;j++)for(let i=0;i<=18;i++){
   const u=i/18,v=j/12,phi=v*Math.PI,a=u*Math.PI*2;
   const bean=new THREE.Vector3(Math.cos(a)*Math.sin(phi)*.145*hero,Math.cos(phi)*.215*hero,Math.sin(a)*Math.sin(phi)*.105*hero);
   // The bean's central furrow is actual recessed geometry, not a drawn stripe.
   const seam=Math.exp(-Math.pow(bean.x/(.028*hero),2))*Math.max(0,Math.sin(a));bean.z-=seam*.043*hero;
   bean.applyEuler(rotation).add(center);
   const cy=-.78+(row+v)/R*1.7,ca=(col+u)/C*Math.PI*2+.1;
   const dest=new THREE.Vector3(Math.sin(ca)*shell(cy),cy,Math.cos(ca)*shell(cy));
   bean.lerp(dest,m);pos.setXYZ(k++,bean.x,bean.y,bean.z);
  }
  pos.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();return geometry;
 },[f]);
 useLayoutEffect(()=>()=>geometry.dispose(),[geometry]);
 const color=new THREE.Color(id%3===0?'#69301a':id%3===1?'#432015':'#7b3c20').lerp(new THREE.Color(cream),m);
 return <><mesh geometry={geometry}><meshStandardMaterial color={color} roughness={lerp(.5,.24,m)} metalness={.05} side={THREE.DoubleSide}/></mesh>{m<.85&&<group position={center} rotation={rotation} scale={hero}><mesh geometry={groove}><meshStandardMaterial color="#190b06" roughness={.8} transparent opacity={1-smooth(m,0,.85)}/></mesh></group>}</>;
};
const Aim:React.FC<{f:number;view:string}>=({f,view})=>{const {camera}=useThree();useLayoutEffect(()=>{
 let x:number,y:number,z:number,target:number;
 if(view==='macro'){x=.1+Math.sin(f*.004)*.25;y=2.8;z=2.6;target=.68;}
 else if(view==='hero'){const q=smooth(f,1320,300);x=lerp(2.5,1.8,q);y=lerp(2.5,2.25,q);z=lerp(7.4,8.1,q);target=.3;}
 else if(view==='pour'){x=2.35-Math.sin(f*.004)*.3;y=2.85;z=6.1;target=.4;}
 else{const q=smooth(f,30,250);x=lerp(.25,2.5,q);y=lerp(1.45,2.5,q);z=lerp(4.5,7.2,q);target=.35;}
 camera.position.set(x,y,z);camera.lookAt(0,target,0);camera.updateProjectionMatrix();
 },[f,view,camera]);return null;};
const Surface:React.FC<{f:number}>=({f})=>{
 const fill=smooth(f,740,245),y=lerp(-.65,.735,fill);
 const geometry=useMemo(()=>{const geometry=new THREE.CircleGeometry(.895,96);const a=geometry.getAttribute('position') as THREE.BufferAttribute;for(let i=0;i<a.count;i++){const x=a.getX(i),z=a.getY(i),r=Math.hypot(x,z);a.setZ(i,Math.sin(r*26-f*.11)*.009*(1-smooth(f,990,180)));}a.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();return geometry;},[f]);useLayoutEffect(()=>()=>geometry.dispose(),[geometry]);
 return <group position={[0,y,0]} scale={[(shell(y)-.06)/.895,1,(shell(y)-.06)/.895]}><mesh geometry={geometry} rotation={[-Math.PI/2,0,0]}><meshPhysicalMaterial color="#4b200d" roughness={.22} metalness={.12} clearcoat={.9}/></mesh><mesh rotation={[-Math.PI/2,0,0]}><ringGeometry args={[.79,.895,96]}/><meshStandardMaterial color="#ad6a2e" roughness={.7} transparent opacity={.82}/></mesh></group>;
};
const Latte:React.FC<{f:number}>=({f})=>{
 const geometry=useMemo(()=>{
  const shape=new THREE.Shape();const points=[];for(let i=0;i<=100;i++){const a=i/100*Math.PI*2;points.push(new THREE.Vector2(Math.sin(a)**3*.40,(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))*.027));}shape.setFromPoints(points);return new THREE.ShapeGeometry(shape,60);
 },[]);const q=smooth(f,980,180);
 return <group position={[0,.752,.03]} scale={q} rotation={[0,.15,0]}><mesh geometry={geometry} rotation={[-Math.PI/2,0,0]}><meshStandardMaterial color="#e5ba78" roughness={.65} side={THREE.DoubleSide}/></mesh>{[.68,.4].map((s,i)=><mesh key={i} geometry={geometry} rotation={[-Math.PI/2,0,0]} position={[0,.003+i*.003,.03]} scale={s}><meshStandardMaterial color={i?'#f2d6a0':'#7b3f17'} roughness={.5} side={THREE.DoubleSide}/></mesh>)}</group>;
};
const Steam:React.FC<{f:number;id:number}>=({f,id})=>{
 const geometry=useMemo(()=>{const g=new THREE.BufferGeometry(),v=[],ix=[];for(let i=0;i<=36;i++)v.push(0,0,0,0,0,0);for(let i=0;i<36;i++){const a=i*2;ix.push(a,a+1,a+2,a+1,a+3,a+2);}g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(ix);const a=g.getAttribute('position') as THREE.BufferAttribute;for(let i=0;i<=36;i++){const u=i/36,y=.92+u*2.1,x=(id-1)*.32+Math.sin(u*8-f*.025+id)*(.06+u*.12),z=Math.cos(u*7-f*.014+id)*.13,w=Math.sin(Math.PI*u)*(.016+u*.018);a.setXYZ(i*2,x-w,y,z);a.setXYZ(i*2+1,x+w,y,z);}a.needsUpdate=true;return g;},[f]);useLayoutEffect(()=>()=>geometry.dispose(),[geometry]);
 return <mesh geometry={geometry}><meshBasicMaterial color="#e9d5ad" side={THREE.DoubleSide} transparent opacity={smooth(f,1010,100)*.09} depthWrite={false}/></mesh>;
};
const Props:React.FC<{f:number}>=({f})=>{
 const form=smooth(f,520,150),rise=smooth(f,620,95),pour=smooth(f,730,25)*(1-smooth(f,965,30));
 const inner=useMemo(()=>new THREE.LatheGeometry([new THREE.Vector2(.60,-.69),new THREE.Vector2(.64,-.65),new THREE.Vector2(.83,.60),new THREE.Vector2(.895,.92)],96),[]);
 const saucer=useMemo(()=>new THREE.LatheGeometry([new THREE.Vector2(0,-.91),new THREE.Vector2(.6,-.91),new THREE.Vector2(1.35,-.85),new THREE.Vector2(1.5,-.78),new THREE.Vector2(1.53,-.74),new THREE.Vector2(1.48,-.71),new THREE.Vector2(.8,-.78),new THREE.Vector2(0,-.82)],96),[]);
 const handle=useMemo(()=>{const pts=Array.from({length:40},(_,i)=>{const a=-Math.PI*.6+i/39*Math.PI*1.2;return new THREE.Vector3(.95+.63*Math.cos(a),.15+.57*Math.sin(a),0);});return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),64,.10,12,false);},[]);
 const logo=useMemo(()=>{const c=document.createElement('canvas');c.width=1024;c.height=512;const x=c.getContext('2d')!;x.clearRect(0,0,1024,512);x.fillStyle=copper;x.textAlign='center';x.direction='rtl';x.font='600 210px ReelVazirmatn';x.fillText('هەناسە',512,280);x.font='46px ReelVazirmatn';x.fillText('قــاوە',512,380);const texture=new THREE.CanvasTexture(c);texture.colorSpace=THREE.SRGBColorSpace;return texture;},[]);
 return <>
 <group scale={form}><mesh position={[0,-.70,0]}><cylinderGeometry args={[.64,.64,.06,64]}/><meshStandardMaterial color={cream} roughness={.35}/></mesh><mesh geometry={inner}><meshStandardMaterial color="#d2bfa0" roughness={.35} side={THREE.DoubleSide}/></mesh><mesh position={[0,.92,0]} rotation={[Math.PI/2,0,0]}><torusGeometry args={[.924,.035,12,96]}/><meshStandardMaterial color={cream} roughness={.2}/></mesh><mesh geometry={handle}><meshStandardMaterial color={cream} roughness={.22}/></mesh><mesh position={[0,.05,.922]}><planeGeometry args={[1.12,.56]}/><meshBasicMaterial map={logo} transparent depthWrite={false}/></mesh></group>
 <group position={[0,lerp(-1.9,0,rise),0]} scale={rise}><mesh geometry={saucer}><meshStandardMaterial color={cream} metalness={.05} roughness={.23} side={THREE.DoubleSide}/></mesh><mesh position={[0,-.735,0]} rotation={[Math.PI/2,0,0]}><torusGeometry args={[1.49,.014,8,96]}/><meshStandardMaterial color={copper} metalness={.75} roughness={.27}/></mesh></group>
 {f>=740&&<Surface f={f}/>}{f>=980&&<Latte f={f}/>}
 {pour>.001&&<group position={[0,2.15,0]} scale={[pour*(.85+Math.sin(f*.3)*.15),1,pour]}><mesh><cylinderGeometry args={[.032,.045,2.9,12]}/><meshPhysicalMaterial color="#642b0a" roughness={.16} clearcoat={1}/></mesh></group>}
 {[0,1,2].map(id=><Steam key={id} id={id} f={f}/>)}
 </>;
};
export const CoffeeWorld:React.FC<{offset?:number;view?:string}>=({offset=0,view='process'})=>{
 const f=useCurrentFrame()+offset,turn=lerp(-.12,.2,smooth(f,680,560));
 return <ThreeCanvas width={1080} height={1920} camera={{fov:35,near:.1,far:100}} gl={{antialias:true,alpha:true,preserveDrawingBuffer:true}} style={{position:'absolute',inset:0}}>
 <color attach="background" args={['#160d09']}/><fog attach="fog" args={['#160d09',12,25]}/><Aim f={f} view={view}/>
 <ambientLight intensity={.75} color="#ad8060"/><directionalLight position={[-3,5,4]} intensity={4.3} color="#ffe6be"/><directionalLight position={[4,2,-3]} intensity={5} color="#b85e2d"/><pointLight position={[-3,.5,-3]} intensity={16} color="#f6b47c"/>
 <mesh rotation={[-Math.PI/2,0,0]} position={[0,-.95,0]}><planeGeometry args={[100,100]}/><meshStandardMaterial color="#24140e" roughness={.52} metalness={.2}/></mesh>
 <mesh position={[0,-.943,0]} rotation={[-Math.PI/2,0,0]}><circleGeometry args={[2.0,64]}/><meshBasicMaterial color="#050302" transparent opacity={.45}/></mesh>
 <group rotation={[0,turn,0]}>
 {Array.from({length:N},(_,id)=><BeanPatch key={id} id={id} f={f}/>)}<Props f={f}/>
 </group>
 </ThreeCanvas>;
};
