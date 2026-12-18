/** Shaping units, not grapheme scrambling: contextual scripts stay word-joined. */
export const joined=(text:unknown):boolean=>typeof text==='string'&&/[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]/u.test(text);
export const motionUnits=(text:string):string[]=>joined(text)?(text.match(/\S+|\s+/gu)??[]):Array.from(text);
