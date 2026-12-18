// Copy to a Reel Kit Remotion project's src/films/main/Film.tsx.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ReelText} from '../../reel-kit/ReelText';
import {BlobMerge} from '../../kit/library/objects/BlobMerge';
import {LensIris} from '../../kit/library/turns/LensIris';
import {GlyphSheen} from '../../kit/library/fx/GlyphSheen';

const First: React.FC = () => <AbsoluteFill style={{background:'#101827',padding:105,justifyContent:'center'}}>
  <ReelText text="بیرۆکەکانت بجووڵێنە" language="ckb" direction="rtl" at={-8} size={96} color="#f5f3eb" />
  <ReelText text="Make your ideas move" at={-8} size={48} color="#91b3ff" style={{marginTop:40}} />
  <BlobMerge at={35} color="#ff7043" y={1360} scale={1.5} />
</AbsoluteFill>;

const Second: React.FC = () => <AbsoluteFill style={{background:'#faf9f6',justifyContent:'center',alignItems:'center',padding:100,gap:90}}>
  <GlyphSheen text="بیرۆکەی نوێ" at={215} dur={55} size={138} fill="#154cf7" light="#71c9ff"
    style={{fontFamily:'ReelVazirmatn',fontWeight:500,direction:'rtl',unicodeBidi:'isolate',letterSpacing:0}} />
  <ReelText text="Reel Kit بۆ کوردی و English" language="ckb" direction="rtl" at={200} size={60} motion="reveal" />
</AbsoluteFill>;

export const Film: React.FC = () => <LensIris from={<First/>} to={<Second/>} at={180} color="#315cce" rim="#91b3ff"/>;
export const JOINS=[{at:166,len:25}];
export const duration=360;
