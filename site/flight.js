"use strict";
(() => {
  const $=id=>document.getElementById(id), F=globalThis.FCFlight, canvas=$("game-canvas"), ctx=canvas.getContext("2d");
  if(!ctx||!F){$("game-unavailable").hidden=false;return;}
  const key="first-contact-abduction-high-v1";
  let storage=true,high=0;
  try{const raw=localStorage.getItem(key);high=F.validHigh(raw!==null&&/^\d{1,8}$/.test(raw)?Number(raw):0);}catch{storage=false;}
  let state=F.create(1,high), keys=F.controls(), pointers=new Map(), raf=0,last=0,acc=0,sound=false,audio=null;
  let lastHud="", lastStatus="";
  const pad=Array.from(document.querySelectorAll("[data-flight]"));
  function save(){
    if(state.high===high)return;
    high=state.high;
    if(storage)try{localStorage.setItem(key,String(high));}catch{storage=false;}
  }
  function resetInputs(){keys=F.controls();pointers.clear();pad.forEach(b=>b.setAttribute("aria-pressed","false"));}
  function input(){const result={...keys};for(const action of pointers.values())result[action]=true;return result;}
  function beep(kind){
    if(!sound||!audio||audio.state!=="running")return;
    try{const oscillator=audio.createOscillator(),gain=audio.createGain(),t=audio.currentTime;
      oscillator.type=kind==="hit"?"triangle":"sine";oscillator.frequency.setValueAtTime(({collect:620,bonus:930,hit:115,level:780,over:180})[kind]||350,t);
      oscillator.frequency.exponentialRampToValueAtTime(kind==="hit"?55:420,t+.13);
      gain.gain.setValueAtTime(.045,t);gain.gain.exponentialRampToValueAtTime(.001,t+.16);
      oscillator.connect(gain);gain.connect(audio.destination);oscillator.start(t);oscillator.stop(t+.17);
    }catch{}
  }
  function ellipse(x,y,rx,ry,color){ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();}
  function polygon(points,fill){ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fillStyle=fill;ctx.fill();}
  function draw(){
    const {ship,sector}=state, desert=sector==="Desert", research=sector==="Research sector";
    const sky=ctx.createLinearGradient(0,0,0,540);sky.addColorStop(0,"#040b17");sky.addColorStop(1,desert?"#503d32":research?"#243347":"#18392c");
    ctx.fillStyle=sky;ctx.fillRect(0,0,960,540);
    for(let i=0;i<110;i++){ctx.fillStyle=i%8?"#648b91":"#bde9d9";ctx.fillRect(8+(i*179.37)%944,8+(i*83.17)%355,i%8?1:2,i%8?1:2);}
    ellipse(805,91,36,36,"#b5d0c3");ellipse(818,80,36,36,"#0a1624");
    polygon([[0,400],[90,290],[210,387],[350,274],[520,397],[690,300],[820,379],[960,290],[960,465],[0,465]],desert?"#493d38":"#1a3336");
    polygon([[0,432],[115,356],[245,416],[415,340],[590,425],[755,366],[960,429],[960,465],[0,465]],desert?"#59473a":"#183027");
    ctx.fillStyle=desert?"#65523c":"#244330";ctx.fillRect(0,F.GROUND,960,75);
    ctx.fillStyle="#659474";ctx.fillRect(0,F.GROUND,960,2);
    if(research){for(let i=0;i<4;i++){const x=40+i*240;ctx.fillStyle="#213c45";ctx.fillRect(x,385,85,80);ctx.fillStyle="#83c6ad";for(let j=0;j<3;j++)ctx.fillRect(x+10+j*25,401,12,9);}}
    else if(!desert){ctx.fillStyle="#30433b";ctx.fillRect(45,394,91,71);polygon([[35,394],[90,351],[146,394]],"#546b57");ctx.fillStyle="#101f1b";ctx.fillRect(75,425,32,40);}
    if(state.beam){const g=ctx.createLinearGradient(0,ship.y,0,F.GROUND);g.addColorStop(0,"#abffd1c9");g.addColorStop(1,"#6aff9c18");const w=30+(F.GROUND-ship.y)*.25;polygon([[ship.x-15,ship.y+13],[ship.x-w,F.GROUND],[ship.x+w,F.GROUND],[ship.x+15,ship.y+13]],g);}
    for(const t of state.targets){
      if(t.type==="drone"){ellipse(t.x,t.y-4,14,8,"#f0d38a");ellipse(t.x,t.y-4,5,5,"#fff2bc");}
      else{ctx.fillStyle="#d0dbd0";ctx.fillRect(t.x-16,t.y-9,28,14);ctx.fillRect(t.x+9,t.y-13,12,12);ctx.fillStyle="#263834";ctx.fillRect(t.x-12,t.y-7,7,7);ctx.fillRect(t.x+2,t.y-3,7,7);ctx.fillStyle="#c6d7cb";for(const x of [-12,-4,6,11])ctx.fillRect(t.x+x,t.y+4,3,9);}
    }
    for(const h of state.hazards){if(h.type==="patrol"){polygon([[h.x-28,h.y],[h.x+24,h.y-10],[h.x+34,h.y],[h.x+5,h.y+6],[h.x-10,h.y+16]],"#d68b80");ellipse(h.x,h.y,6,3,"#ffdbb0");}else{ellipse(h.x,h.y,9,13,"#ff9a78");ellipse(h.x,h.y,3,7,"#ffe7c1");}}
    if(state.level>=2){ctx.fillStyle="#69716a";ctx.fillRect(763,F.GROUND-23,34,23);ctx.fillRect(775,F.GROUND-40,10,22);}
    ctx.globalAlpha=state.invulnerable>0?.68:1;
    ellipse(ship.x,ship.y-18,24,19,"#4b8b83");ellipse(ship.x,ship.y,48,14,"#b9d0c6");ellipse(ship.x,ship.y+7,36,8,"#36574e");ellipse(ship.x,ship.y+12,14,4,"#a8ffd0");for(const x of [-35,-20,20,35])ellipse(ship.x+x,ship.y+2,3,2,"#d3ffdb");ctx.globalAlpha=1;
    ctx.font="17px monospace";ctx.fillStyle="#d2f4e1";ctx.fillText("SECTOR "+state.level+" // "+sector.toUpperCase(),18,28);ctx.textAlign="right";ctx.fillText("TARGETS "+state.collected+"/"+state.quota,942,28);ctx.textAlign="left";
    if(state.status!=="running"){ctx.fillStyle="#04100cce";ctx.fillRect(0,0,960,540);ctx.textAlign="center";ctx.fillStyle="#b6ffce";ctx.font="bold 42px monospace";ctx.fillText(state.status==="ready"?"FLIGHT ACADEMY":state.status==="paused"?"MISSION PAUSED":"MISSION COMPLETE",480,250);ctx.font="20px monospace";ctx.fillText(state.status==="ready"?"Select Start mission":state.status==="paused"?"Select Resume":"Review pilot debriefing",480,293);ctx.textAlign="left";}
  }
  function hud(force=false){
    const sig=[state.score,state.high,state.level,Math.ceil(state.remaining),state.hull,Math.round(state.energy),state.status,state.totalCollected].join("|");
    if(!force&&sig===lastHud)return;lastHud=sig;
    for(const [id,value] of Object.entries({score:state.score,high:state.high,level:state.level,time:Math.ceil(state.remaining),hull:state.hull}))$("game-"+id).textContent=String(value);
    $("game-energy").value=Math.round(state.energy);
    $("game-start").disabled=state.status!=="ready";
    $("game-clear").disabled=["running","paused"].includes(state.status);
    $("game-pause").disabled=!["running","paused"].includes(state.status);
    $("game-pause").textContent=state.status==="paused"?"Resume":"Pause";
    pad.forEach(b=>b.disabled=state.status!=="running");
    $("game-debrief").textContent=state.status==="ready"?"Awaiting first sortie.":F.rank(state.score)+" / "+state.totalCollected+" targets recovered / "+state.score+" points.";
    $("game-storage").textContent=storage?"Personal records are stored on this device.":"Local storage unavailable. Records last for this session only.";
    const status=state.status==="ready"?"Flight academy ready. Select Start mission.":state.status==="paused"?"Mission paused. Resume when ready.":state.status==="over"?state.reason+" "+F.rank(state.score)+".":"Mission active / "+state.sector+" / Recover "+state.quota+" targets.";
    if(status!==lastStatus){$("game-status").textContent=status;lastStatus=status;}
  }
  function stopLoop(){if(raf)cancelAnimationFrame(raf);raf=0;last=0;acc=0;}
  function loop(now){
    raf=0;if(state.status!=="running")return;
    if(!last)last=now;acc+=Math.min(.1,(now-last)/1000);last=now;
    while(acc>=1/60&&state.status==="running"){F.step(state,input(),1/60);for(const event of state.events)beep(event);acc-=1/60;}
    save();draw();hud();
    if(state.status==="running")raf=requestAnimationFrame(loop);else{resetInputs();stopLoop();hud(true);}
  }
  function run(){if(!raf){last=0;acc=0;raf=requestAnimationFrame(loop);}}
  function start(){if(state.status!=="ready")return;F.start(state);resetInputs();hud(true);draw();canvas.focus();run();}
  function pause(){
    if(!["running","paused"].includes(state.status))return;
    F.pause(state);resetInputs();stopLoop();save();hud(true);draw();if(state.status==="running"){canvas.focus();run();}
  }
  function autoPause(){if(state.status==="running")pause();}
  $("game-start").addEventListener("click",start);
  $("game-pause").addEventListener("click",pause);
  $("game-restart").addEventListener("click",()=>{stopLoop();resetInputs();save();state=F.create(Date.now()>>>0,high);lastHud="";hud(true);draw();});
  $("game-clear").addEventListener("click",()=>{high=0;state.high=0;try{if(storage)localStorage.removeItem(key);}catch{storage=false;}hud(true);});
  $("game-sound").addEventListener("click",async()=>{if(sound){sound=false;}else{try{audio=audio||new (window.AudioContext||window.webkitAudioContext)();await audio.resume();sound=audio.state==="running";}catch{sound=false;}}$("game-sound").setAttribute("aria-pressed",String(sound));$("game-sound").textContent=sound?"Sound on":"Sound off";});
  const mapping={ArrowLeft:"left",a:"left",ArrowRight:"right",d:"right",ArrowUp:"up",w:"up",ArrowDown:"down",s:"down"," ":"beam"};
  canvas.addEventListener("keydown",e=>{const k=e.key.length===1?e.key.toLowerCase():e.key;if(k==="p"){e.preventDefault();if(!e.repeat)pause();return;}if(Object.hasOwn(mapping,k)&&state.status==="running"){e.preventDefault();keys[mapping[k]]=true;}});
  canvas.addEventListener("keyup",e=>{const k=e.key.length===1?e.key.toLowerCase():e.key;if(Object.hasOwn(mapping,k)){e.preventDefault();keys[mapping[k]]=false;}});
  canvas.addEventListener("blur",()=>{keys=F.controls();});
  for(const b of pad){
    b.setAttribute("aria-pressed","false");
    b.addEventListener("pointerdown",e=>{if(state.status!=="running"||e.button!==0)return;e.preventDefault();pointers.set(e.pointerId,b.dataset.flight);b.setPointerCapture(e.pointerId);b.setAttribute("aria-pressed","true");});
    const release=e=>{pointers.delete(e.pointerId);b.setAttribute("aria-pressed",String([...pointers.values()].includes(b.dataset.flight)));};
    for(const event of ["pointerup","pointercancel","lostpointercapture"])b.addEventListener(event,release);
    b.addEventListener("keydown",e=>{if((e.key===" "||e.key==="Enter")&&state.status==="running"){e.preventDefault();keys[b.dataset.flight]=true;b.setAttribute("aria-pressed","true");}});
    b.addEventListener("keyup",e=>{if(e.key===" "||e.key==="Enter"){e.preventDefault();keys[b.dataset.flight]=false;b.setAttribute("aria-pressed","false");}});
    b.addEventListener("blur",()=>{keys[b.dataset.flight]=false;b.setAttribute("aria-pressed","false");});
  }
  document.addEventListener("visibilitychange",()=>{if(document.hidden)autoPause();});
  window.addEventListener("blur",autoPause);
  new MutationObserver(()=>{if($("abduction").hidden)autoPause();}).observe($("abduction"),{attributes:true,attributeFilter:["hidden"]});
  $("game-console").hidden=false;hud(true);draw();
})();
