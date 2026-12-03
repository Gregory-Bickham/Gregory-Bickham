"use strict";
(function(root){
  // Public puzzle data; progression is local entertainment, not an access-control boundary.
  const VERSION=1, ORDER=Object.freeze(["relay","glyph","sector","final"]);
  const GLYPHS=Object.freeze(Array.from({length:26},(_,i)=>Object.freeze({letter:String.fromCharCode(65+i),symbol:"G"+String(i+1).padStart(2,"0"),group:Math.floor(i/5),marks:i%5+1})));
  const puzzles=Object.freeze({
    relay:Object.freeze({title:"Relay intercept",cipher:"46 49 52 53 54 20 43 4F 4E 54 41 43 54",hint:"The profile's first intercepted transmission uses hexadecimal ASCII.",answer:"FIRST CONTACT"}),
    glyph:Object.freeze({title:"Glyph sequence",cipher:"G20 G08 G05 / G22 G01 G21 G12 G20",hint:"Each G-number corresponds to one letter on the glyph reference panel. A slash separates words.",answer:"THE VAULT"}),
    sector:Object.freeze({title:"Navigation intercept",cipher:"SECTOR 51 / SENSOR LOG",hint:"Inspect Anomaly Sector 51 in Star Navigation; the station log contains a two-word response.",answer:"EMERALD SIGNAL"}),
    final:Object.freeze({title:"Final transmission",cipher:"VJG VGEJPQNQIA KU QWV VJGTG",hint:"The second intercepted profile transmission shifts letters forward by two. Reverse that shift.",answer:"THE TECHNOLOGY IS OUT THERE"})
  });
  const KONAMI=Object.freeze(["ArrowUp","ArrowUp","ArrowDown","ArrowDown","ArrowLeft","ArrowRight","ArrowLeft","ArrowRight","b","a"]);
  const empty=()=>({version:VERSION,solved:[],discoveries:[]});
  const KNOWN=Object.freeze(["terminal","konami","sector"]);
  function validate(raw){
    const state=empty();
    if(!raw||raw.version!==VERSION||!Array.isArray(raw.solved)||!Array.isArray(raw.discoveries))return state;
    // Only a contiguous prefix of the known puzzle sequence is valid.
    for(let i=0;i<ORDER.length;i++){if(raw.solved[i]!==ORDER[i])break;state.solved.push(ORDER[i]);}
    state.discoveries=KNOWN.filter(k=>raw.discoveries.includes(k));return state;
  }
  function normalize(value){return typeof value==="string"&&value.length<=120?value.trim().toUpperCase().replace(/\s+/g," "):"";}
  function next(state){return ORDER[state.solved.length]||null;}
  function submit(state,id,value){
    const s=validate(state);
    if(!Object.hasOwn(puzzles,id)||next(s)!==id)return {state:s,result:"locked"};
    if(normalize(value)!==puzzles[id].answer)return {state:s,result:"incorrect"};
    s.solved.push(id);return {state:s,result:"solved"};
  }
  function discover(state,id){const s=validate(state);if(KNOWN.includes(id)&&!s.discoveries.includes(id))s.discoveries.push(id);return validate(s);}
  function clearance(state){return ["Observer","Relay analyst","Glyph specialist","Vault operative","First Contact director"][validate(state).solved.length];}
  function advance(index,key){const k=key.length===1?key.toLowerCase():key;const current=Number.isInteger(index)&&index>=0&&index<KONAMI.length?index:0;if(k===KONAMI[current])return current+1;return k===KONAMI[0]?1:0;}
  root.FCVault=Object.freeze({VERSION,ORDER,GLYPHS,puzzles,KONAMI,empty,validate,normalize,next,submit,discover,clearance,advance});
})(globalThis);
