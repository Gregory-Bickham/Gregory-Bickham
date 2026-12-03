"use strict";
(() => {
  const V=globalThis.FCVault,$=id=>document.getElementById(id),key="first-contact-black-vault-v1";
  let storage=true,state=V.empty(),konami=0;
  try{const raw=localStorage.getItem(key);if(raw!==null&&raw.length<=2048){try{state=V.validate(JSON.parse(raw));}catch{state=V.empty();}}}catch{storage=false;}
  const dossiers={
    relay:["BV-001 / RELAY RECOVERY","The relay was the first fragment. A second transmission uses the G-series alphabet. Consult the reference panel."],
    glyph:["BV-002 / GLYPH NETWORK","The vault sequence points to a navigation anomaly. Inspect Sector 51 in the celestial map."],
    sector:["BV-003 / EMERALD SIGNAL","The anomaly confirms the second intercepted profile message. Reverse the two-letter shift."],
    final:["BV-004 / FIRST CONTACT","FINAL TRANSMISSION: THE TECHNOLOGY IS OUT THERE. Curiosity is the key. Reverse Engineer. Develop. Evolve."]
  };
  const achievements={terminal:"Console infiltrator",konami:"Legacy sequence recovered",sector:"Anomaly investigator"};
  function save(){if(storage)try{localStorage.setItem(key,JSON.stringify(state));}catch{storage=false;}}
  function paragraph(text){const p=document.createElement("p");p.textContent=text;return p;}
  function render(){
    $("vault-clearance").textContent=V.clearance(state);
    $("vault-count").textContent=state.solved.length+" / 4";
    $("vault-discoveries").textContent=state.discoveries.length+" / 3";
    $("vault-storage").textContent=storage?"Discovery progress is stored on this device.":"Local storage unavailable. Progress lasts for this session.";
    const id=V.next(state),p=id?V.puzzles[id]:null;
    $("vault-puzzle-title").textContent=p?p.title:"All transmissions recovered";
    $("vault-cipher").textContent=p?p.cipher:"SIGNAL COMPLETE // BLACK VAULT";
    $("vault-form").hidden=!p;$("vault-hint").hidden=!p;
    $("vault-hint-text").hidden=true;$("vault-hint").setAttribute("aria-expanded","false");$("vault-hint-text").textContent=p?p.hint:"";
    $("vault-dossiers").replaceChildren();
    if(!state.solved.length)$("vault-dossiers").append(paragraph("No recovered dossiers."));
    for(const code of state.solved){const detail=document.createElement("details"),summary=document.createElement("summary");summary.textContent=dossiers[code][0];detail.append(summary,paragraph(dossiers[code][1]));$("vault-dossiers").append(detail);}
    $("vault-legacy").replaceChildren();
    if(state.solved.includes("relay")){
      const legacy=document.createElement("details"),title=document.createElement("summary");
      title.textContent="BV-009 / LEGACY INPUT PROTOCOL";
      legacy.append(title,paragraph("An input sequence recovered from Earth's early gaming era, circa 1986. Originally associated with a Japanese entertainment system developer. Ten inputs. No terminal required."));
      legacy.append(paragraph("Use the keyboard outside the flight simulator or text fields. The legacy input panel below accepts the same sequence."));
      const panel=document.createElement("div");panel.className="control-bank";
      panel.setAttribute("role","group");panel.setAttribute("aria-label","Legacy input panel");
      const feedback=paragraph("Awaiting legacy sequence.");feedback.setAttribute("role","status");
      let touchSequence=0;
      for(const [label,code] of [["Up","ArrowUp"],["Down","ArrowDown"],["Left","ArrowLeft"],["Right","ArrowRight"],["B","b"],["A","a"]]){
        const button=document.createElement("button");button.type="button";button.textContent=label;
        button.addEventListener("click",()=>{touchSequence=V.advance(touchSequence,code);if(touchSequence===V.KONAMI.length){touchSequence=0;enter("konami");$("vault-title").focus();$("vault-feedback").textContent="LEGACY SEQUENCE RECOVERED";}else feedback.textContent="Legacy input received.";});
        panel.append(button);
      }
      legacy.append(panel,feedback);$("vault-legacy").append(legacy);
    }
    $("vault-achievements").replaceChildren();
    for(const [id,name] of Object.entries(achievements))$("vault-achievements").append(paragraph((state.discoveries.includes(id)?"RECOVERED / "+name:"UNIDENTIFIED / Discovery pending")));
  }
  // Original line-mark alphabet: five group designs and one to five small marks.
  const ns="http://www.w3.org/2000/svg";
  function glyph(tag,attrs){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));return e;}
  const shapes=["M8 28L24 5 40 28Z","M8 8H40V28H8Z","M24 4L42 18 24 32 6 18Z","M8 8L40 28M40 8L8 28","M8 18Q24 -3 40 18Q24 39 8 18Z","M24 4V32M8 18H40"];
  for(const g of V.GLYPHS){
    const card=document.createElement("div"),svg=glyph("svg",{viewBox:"0 0 48 48","aria-hidden":"true"});
    svg.append(glyph("path",{d:shapes[g.group],stroke:"#9cf5c5","stroke-width":2,fill:"none"}));
    for(let i=0;i<g.marks;i++)svg.append(glyph("circle",{cx:8+i*8,cy:40,r:2,fill:"#8be6c0"}));
    card.append(svg,paragraph(g.symbol+" / "+g.letter));$("glyph-grid").append(card);
  }
  function discover(id){if(state.discoveries.includes(id))return;state=V.discover(state,id);save();render();}
  function enter(id){discover(id);location.hash="vault";}
  $("vault-form").addEventListener("submit",e=>{e.preventDefault();const field=$("vault-answer"),id=V.next(state);const result=V.submit(state,id,field.value);state=result.state;field.value="";if(result.result==="solved"){save();render();$("vault-feedback").textContent="TRANSMISSION DECODED // "+V.clearance(state);if(V.next(state))field.focus();else $("vault-puzzle-title").setAttribute("tabindex","-1"),$("vault-puzzle-title").focus();}else $("vault-feedback").textContent="Signal mismatch. Review the cipher or reveal its hint.";});
  $("vault-hint").addEventListener("click",()=>{$("vault-hint-text").hidden=false;$("vault-hint").setAttribute("aria-expanded","true");});
  $("vault-reset").addEventListener("click",()=>{$("vault-reset-confirm").hidden=false;$("vault-reset-no").focus();});
  $("vault-reset-no").addEventListener("click",()=>{$("vault-reset-confirm").hidden=true;$("vault-reset").focus();});
  $("vault-reset-yes").addEventListener("click",()=>{state=V.empty();if(storage)try{localStorage.removeItem(key);}catch{storage=false;}$("vault-reset-confirm").hidden=true;render();$("vault-feedback").textContent="Discovery record reset.";$("vault-reset").focus();});
  window.addEventListener("fc-vault-discovery",e=>{if(e.detail==="terminal"||e.detail==="sector")discover(e.detail);});
  document.addEventListener("keydown",e=>{
    if(e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.target.closest?.("input,textarea,select,button,[contenteditable],canvas")||!$("abduction").hidden){konami=0;return;}
    konami=V.advance(konami,e.key);
    if(konami===V.KONAMI.length){konami=0;enter("konami");}
  });
  $("vault-console").hidden=false;render();
})();
