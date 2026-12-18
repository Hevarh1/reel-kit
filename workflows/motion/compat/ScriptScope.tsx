import React,{useEffect,useState,createContext,useContext} from 'react';
import {AbsoluteFill,cancelRender,continueRender,delayRender} from 'remotion';
import {loadReelFonts} from '../ReelText';
export const ScriptLanguage=createContext('en');
export const useScriptStyle=(text:string,style:React.CSSProperties)=>{const language=useContext(ScriptLanguage);return ['ckb','ar','fa'].includes(language)?{...style,fontFamily:'ReelVazirmatn',letterSpacing:0,direction:style.direction??'rtl' as const}:scriptStyle(text,style);};
import {joined} from './units';
export {joined,motionUnits} from './units';
export const scriptStyle=(text:string,style:React.CSSProperties):React.CSSProperties=>joined(text)?{...style,fontFamily:'ReelVazirmatn',letterSpacing:0,direction:'rtl'}:style;
/** Wait before measuring; inline legacy fonts must match their measured script face. */
export const ScriptScope:React.FC<{language?:string;children:React.ReactNode}>=({language='en',children})=>{
 const [ready,setReady]=useState(false),[handle]=useState(()=>delayRender('Reel Kit script fonts'));
 useEffect(()=>{loadReelFonts().then(()=>{setReady(true);continueRender(handle);}).catch(cancelRender);},[handle]);
 const rtl=['ckb','ar','fa'].includes(language);
 return <ScriptLanguage.Provider value={language}><AbsoluteFill lang={language} dir={rtl?'rtl':'ltr'} className={rtl?'reel-joined':'reel-latin'}>
 {rtl&&<style>{`.reel-joined *:not([lang=en]):not([dir=ltr]) {font-family:ReelVazirmatn,sans-serif!important;letter-spacing:0!important}.reel-joined [dir=ltr] {direction:ltr}`}</style>}
 {ready?children:null}</AbsoluteFill></ScriptLanguage.Provider>;
};
