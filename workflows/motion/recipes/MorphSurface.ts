/** Subject-independent parametric geometry. Fresh bounds prevent missing moving parts. */
import {useLayoutEffect,useMemo,type DependencyList} from 'react';
import {BufferGeometry,Float32BufferAttribute} from 'three';
export type SurfaceSampler=(u:number,v:number)=>readonly [number,number,number];
export function buildMorphSurface(sample:SurfaceSampler,columns=24,rows=16):BufferGeometry {
 if(!Number.isInteger(columns)||!Number.isInteger(rows)||Math.min(columns,rows)<2||Math.max(columns,rows)>256)throw new Error('Use 2–256 integer surface subdivisions.');
 const vertices:number[]=[],indices:number[]=[];
 for(let j=0;j<=rows;j++)for(let i=0;i<=columns;i++){
  const point=sample(i/columns,j/rows);
  if(point.length!==3||!point.every(Number.isFinite))throw new Error('Surface samples must contain three finite coordinates.');
  vertices.push(...point);
 }
 for(let j=0;j<rows;j++)for(let i=0;i<columns;i++){const a=j*(columns+1)+i,b=a+1,c=a+columns+1,d=c+1;indices.push(a,b,c,b,d,c);}
 const geometry=new BufferGeometry();geometry.setAttribute('position',new Float32BufferAttribute(vertices,3));geometry.setIndex(indices);
 geometry.computeVertexNormals();geometry.computeBoundingBox();geometry.computeBoundingSphere();return geometry;
}
/** Include frame and every changing input in dependencies. Sampling is synchronous,
 * before drawing; no post-capture vertex mutation or stale frustum bounds.
 */
export function useMorphSurface(sample:SurfaceSampler,dependencies:DependencyList,columns=24,rows=16):BufferGeometry {
 const geometry=useMemo(()=>buildMorphSurface(sample,columns,rows),dependencies);
 useLayoutEffect(()=>()=>geometry.dispose(),[geometry]);return geometry;
}
