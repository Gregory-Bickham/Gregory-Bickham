"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const canvas=$("craft-canvas"), ctx=canvas.getContext("2d");
  const clamp=(n,min,max)=>Math.max(min,Math.min(max,n));
  const rad=Math.PI/180;
  const components={
    hull:["Hull","FC-001 external hull assembly. Inspect the layered outer shell and contour geometry."],
    dome:["Dome","Observation dome assembly. Inspect the upper enclosure and panoramic contour."],
    ring:["Signal ring","Circumferential signal ring. Inspect the perimeter nodes and sensor-band geometry."],
    core:["Collector core","Collector core assembly. Inspect the central aperture and lower housing."]
  };
  const view={yaw:25,pitch:24,zoom:1,component:"hull"};
  const faces=[];
  // A genuinely three-dimensional, axisymmetric mesh, projected and depth-sorted on the CPU.
  // Segments are angular; vertical cross-sections are separate material bands.
  function mesh(profile,material,group,segments=64){
    for(let j=0;j<profile.length-1;j++)for(let i=0;i<segments;i++){
      const a=i*2*Math.PI/segments,b=(i+1)*2*Math.PI/segments;
      const p=(r,y,t)=>[r*Math.cos(t),y,r*Math.sin(t)];
      const [r1,y1]=profile[j],[r2,y2]=profile[j+1];
      faces.push({points:[p(r1,y1,a),p(r1,y1,b),p(r2,y2,b),p(r2,y2,a)],material,group});
    }
  }
  mesh([[0,-18],[78,-26],[148,-23],[218,-9],[252,0],[218,16],[150,34],[70,40],[0,39]],[118,155,160],"hull");
  mesh([[0,-92],[34,-87],[62,-71],[83,-47],[88,-26]],[63,169,148],"dome");
  mesh([[237,-6],[252,-4],[257,0],[252,6],[237,9]],[89,210,168],"ring");
  mesh([[0,45],[38,45],[55,40],[61,33]],[129,250,196],"core");
  // Small recessed signal nodes break rotational symmetry.
  for(let i=0;i<12;i++){
    const t=i*Math.PI/6, width=.043;
    const p=(r,y,a)=>[r*Math.cos(a),y,r*Math.sin(a)];
    faces.push({points:[p(242,4,t-width),p(242,4,t+width),p(241,12,t+width),p(241,12,t-width)],material:[178,255,212],group:"ring"});
  }
  function transform(p){
    const a=view.yaw*rad,b=view.pitch*rad,c=Math.cos(a),s=Math.sin(a),d=Math.cos(b),e=Math.sin(b);
    const x=p[0]*c-p[2]*s,z=p[0]*s+p[2]*c;
    return [x,p[1]*d-z*e,p[1]*e+z*d];
  }
  function project(p){const scale=620/(850-p[2])*view.zoom;return [480+p[0]*scale,270+p[1]*scale];}
  function drawCraft(){
    if(!ctx)return;
    ctx.clearRect(0,0,960,540);
    ctx.fillStyle="#071319";ctx.fillRect(0,0,960,540);
    ctx.strokeStyle="#24483e";ctx.lineWidth=1;
    for(let x=0;x<=960;x+=48){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,540);ctx.stroke();}
    for(let y=0;y<=540;y+=45){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(960,y);ctx.stroke();}
    ctx.strokeStyle="#3f7b67";ctx.beginPath();ctx.moveTo(480,0);ctx.lineTo(480,540);ctx.moveTo(0,270);ctx.lineTo(960,270);ctx.stroke();
    const transformed=faces.map(f=>({ ...f,p:f.points.map(transform)}));
    transformed.sort((a,b)=>a.p.reduce((n,p)=>n+p[2],0)-b.p.reduce((n,p)=>n+p[2],0));
    for(const f of transformed){
      const [a,b,c]=f.p;
      const u=b.map((v,i)=>v-a[i]),v=c.map((v,i)=>v-a[i]);
      const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
      const length=Math.hypot(...n)||1;
      const light=.52+.48*Math.abs((n[0]*-.42+n[1]*-.63+n[2]*.65)/length);
      const highlight=f.group===view.component;
      const color=f.material.map((x,i)=>Math.round(clamp(x*light+(highlight?[14,23,15][i]:0),0,255)));
      ctx.beginPath();f.p.forEach((p,i)=>{const [x,y]=project(p);if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);});ctx.closePath();
      ctx.fillStyle="rgb("+color.join(",")+")";ctx.fill();
      ctx.strokeStyle=highlight?"rgba(166,255,218,.35)":"rgba(16,42,39,.30)";ctx.lineWidth=.55;ctx.stroke();
    }
    ctx.fillStyle="#a9e4cd";ctx.font="19px monospace";ctx.fillText("FC-001 // INSPECTION MODEL",22,30);
    ctx.fillText("SELECTED: "+components[view.component][0].toUpperCase(),22,518);
    ctx.textAlign="right";ctx.fillText("ZOOM "+Math.round(view.zoom*100)+"%",938,30);ctx.textAlign="left";
  }
  function updateCraft(){
    view.yaw=((view.yaw%360)+360)%360;view.pitch=clamp(view.pitch,-80,80);view.zoom=clamp(view.zoom,.65,1.65);
    $("craft-readout").textContent="Rotation "+Math.round(view.yaw)+"°, tilt "+Math.round(view.pitch)+"°, zoom "+Math.round(view.zoom*100)+"%.";
    drawCraft();
  }
  if(ctx){
    $("craft-interactive").hidden=false;
    document.querySelectorAll("[data-craft]").forEach(btn=>btn.addEventListener("click",()=>{
      switch(btn.dataset.craft){
        case "left":view.yaw-=15;break;case "right":view.yaw+=15;break;case "up":view.pitch+=15;break;case "down":view.pitch-=15;break;case "in":view.zoom+=.15;break;case "out":view.zoom-=.15;break;
        case "reset":Object.assign(view,{yaw:25,pitch:24,zoom:1});break;
      }updateCraft();
    }));
    document.querySelectorAll("[data-component]").forEach(btn=>btn.addEventListener("click",()=>{
      view.component=btn.dataset.component;
      document.querySelectorAll("[data-component]").forEach(b=>b.setAttribute("aria-pressed",String(b===btn)));
      $("component-title").textContent=components[view.component][0];$("component-report").textContent=components[view.component][1];drawCraft();
    }));
    let drag=null;
    canvas.addEventListener("pointerdown",e=>{if(drag||e.button!==0)return;drag={id:e.pointerId,x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);});
    canvas.addEventListener("pointermove",e=>{if(!drag||drag.id!==e.pointerId)return;view.yaw+=(e.clientX-drag.x)*.65;view.pitch+=(e.clientY-drag.y)*.65;drag.x=e.clientX;drag.y=e.clientY;updateCraft();});
    const end=e=>{if(drag?.id===e.pointerId)drag=null;};
    canvas.addEventListener("pointerup",end);canvas.addEventListener("pointercancel",end);canvas.addEventListener("lostpointercapture",end);
    updateCraft();
  }
  const celestial=[
    {id:"station",name:"First Contact Station",x:450,y:250,description:"Division research station and departure point."},
    {id:"relay",name:"Deep-space Relay",x:180,y:120,description:"Long-range communications outpost and deep-space relay."},
    {id:"horizon",name:"Event Horizon Observatory",x:690,y:112,description:"Remote observation sector on the edge of the horizon."},
    {id:"nebula",name:"Emerald Nebula",x:735,y:355,description:"Emerald cloud research sector. Observation coordinates available."},
    {id:"archive",name:"Archive Moon",x:200,y:370,description:"Lunar archive and research records outpost."},
    {id:"anomaly",name:"Anomaly Sector 51",x:475,y:85,description:"Unidentified signal detected. Sector inspection authorized. BV-007 response: EMERALD SIGNAL."}
  ];
  let repos=null,mode="celestial",selected="station",zoom=1,course=null;
  const svg=$("star-map"), ns="http://www.w3.org/2000/svg",dest=$("destination");
  function node(tag,attrs={},label){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));if(label!==undefined)e.textContent=label;return e;}
  function points(){
    if(mode==="celestial")return celestial;
    return (repos||[]).slice(0,20).map((r,i,all)=>{const a=-Math.PI/2+2*Math.PI*i/Math.max(1,all.length);return {id:"repo-"+i,name:r.name,x:450+310*Math.cos(a),y:250+165*Math.sin(a),description:"Public repository. Primary language: "+r.language+". Constellation node.",repo:r.name};});
  }
  function selectedPoint(){return points().find(p=>p.id===selected);}
  function drawMap(){
    svg.replaceChildren();svg.setAttribute("viewBox",[450-450/zoom,250-250/zoom,900/zoom,500/zoom].join(" "));
    svg.append(node("rect",{width:900,height:500,fill:"#07151b"}));
    for(let i=0;i<95;i++)svg.append(node("circle",{cx:12+(i*113.7)%876,cy:12+(i*73.9)%476,r:i%9===0?1.7:.65,fill:"#80b4ab",opacity:i%3===0?.8:.38}));
    for(const r of [90,160,230,310])svg.append(node("ellipse",{cx:450,cy:250,rx:r,ry:r*.55,fill:"none",stroke:"#31594e","stroke-dasharray":"4 7"}));
    for(const p of points()){
      svg.append(node("path",{d:"M450 250L"+p.x+" "+p.y,stroke:"#315e50","stroke-dasharray":"5 7",fill:"none"}));
    }
    if(course){const p=points().find(p=>p.id===course);if(p)svg.append(node("path",{d:"M450 250L"+p.x+" "+p.y,stroke:"#a1ffcb","stroke-width":3,"stroke-dasharray":"8 5",fill:"none"}));}
    for(const p of points()){
      const g=node("g",{"data-point":p.id,class:"star-point"});
      g.append(node("circle",{cx:p.x,cy:p.y,r:23,fill:"transparent"}),node("circle",{cx:p.x,cy:p.y,r:p.id===selected?18:11,fill:"#173e35",stroke:p.id===selected?"#c2ffdd":"#65bba1","stroke-width":p.id===selected?3:1.5}),node("circle",{cx:p.x,cy:p.y,r:4,fill:"#bdffdc"}),node("title",{},p.name));
      const index=points().findIndex(q=>q.id===p.id);
      g.append(node("text",{x:p.x,y:p.y+34,fill:"#b4ebd4","font-size":16,"text-anchor":"middle","font-family":"monospace"},mode==="repositories"?String(index+1).padStart(2,"0"):p.name));
      g.addEventListener("click",()=>{selected=p.id;dest.value=p.id;inspect();});
      svg.append(g);
    }
  }
  function inspect(){
    const p=selectedPoint(),link=$("repository-link");
    if(mode==="celestial"&&p?.id==="anomaly")window.dispatchEvent(new CustomEvent("fc-vault-discovery",{detail:"sector"}));
    $("destination-title").textContent=p?.name||"No destination available";
    $("destination-report").textContent=p?.description||"The public repository snapshot is unavailable or empty.";
    link.hidden=!p?.repo;
    if(p?.repo)link.href="https://github.com/Gregory-Bickham/"+encodeURIComponent(p.repo);
    else link.removeAttribute("href");
    drawMap();
  }
  function setMode(next){
    mode=next;zoom=1;course=null;
    document.querySelectorAll("[data-map]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.map===mode)));
    dest.replaceChildren();const items=points();selected=items[0]?.id||"";
    items.forEach((p,i)=>{const option=document.createElement("option");option.value=p.id;option.textContent=mode==="repositories"?String(i+1).padStart(2,"0")+" / "+p.name:p.name;dest.append(option);});
    dest.disabled=!items.length;
    for(const id of ["select-destination","plot-course","scan-sector"])$(id).disabled=!items.length;
    $("map-status").textContent=mode==="celestial"?"Celestial sector ready. Coordinates loaded.":repos===null?"Public repository snapshot unavailable.":repos.length===0?"No public repositories in the published snapshot.":items.length+" of "+repos.length+" public repositories shown. Constellation synchronized.";
    $("navigation-status").textContent="Navigation systems standby.";
    inspect();
  }
  $("star-interactive").hidden=false;
  document.querySelectorAll("[data-map]").forEach(b=>b.addEventListener("click",()=>setMode(b.dataset.map)));
  document.querySelectorAll("[data-map-action]").forEach(b=>b.addEventListener("click",()=>{zoom=b.dataset.mapAction==="reset"?1:clamp(zoom+(b.dataset.mapAction==="in"?.25:-.25),1,2);drawMap();$("map-status").textContent=mode==="repositories"&&repos===null?"Public repository snapshot unavailable.":mode==="repositories"&&repos.length===0?"No public repositories in the published snapshot.":(mode==="celestial"?"Celestial sector":points().length+" of "+repos.length+" public repositories shown")+" / Zoom "+Math.round(zoom*100)+"%. Sector display ready.";}));
  dest.addEventListener("change",()=>{selected=dest.value;inspect();});
  $("select-destination").addEventListener("click",()=>{selected=dest.value;inspect();});
  $("plot-course").addEventListener("click",()=>{const p=selectedPoint();if(!p)return;course=p.id;drawMap();$("navigation-status").textContent="NAVIGATION: course plotted to "+p.name+". Awaiting next command.";});
  $("scan-sector").addEventListener("click",()=>{const p=selectedPoint();if(!p)return;$("navigation-status").textContent="SENSOR SWEEP: scan complete for "+p.name+". "+(mode==="repositories"?"Public metadata only.":"Sector sweep complete.");});
  setMode("celestial");
  fetch("repositories.json",{credentials:"omit",cache:"no-store",redirect:"error"}).then(r=>{if(!r.ok)throw Error("unavailable");return r.json();}).then(data=>{
    if(!data||data.version!==1||data.state!=="ready"||!Array.isArray(data.repositories)||data.repositories.length>1000)throw Error("invalid");
    const seen=new Set();
    for(const r of data.repositories){
      if(!r||typeof r.name!=="string"||!/^[A-Za-z0-9_.-]{1,100}$/.test(r.name)||r.name==="."||r.name===".."||r.name.toLowerCase()==="gregory-bickham"||seen.has(r.name.toLowerCase())||typeof r.language!=="string"||!/^[A-Za-z0-9 +#_.()/-]{1,60}$/.test(r.language))throw Error("invalid");
      seen.add(r.name.toLowerCase());
    }
    repos=data.repositories;if(mode==="repositories")setMode(mode);
  }).catch(()=>{repos=null;if(mode==="repositories")setMode(mode);});
})();
