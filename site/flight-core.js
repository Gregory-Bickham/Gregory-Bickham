"use strict";
(function(root){
  const W=960,H=540,GROUND=465,MAX_SCORE=99999999,MAX_LEVEL=30;
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
  const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
  const controls=()=>({left:false,right:false,up:false,down:false,beam:false});
  function random(s){s.seed=(Math.imul(s.seed,1664525)+1013904223)>>>0;return s.seed/4294967296;}
  function target(s,i){
    const bonus=i%5===4;
    return {id:i,x:100+random(s)*760,y:GROUND-14,type:bonus?"drone":"cattle",lift:0,value:bonus?250:100};
  }
  function sector(level){return ["Farmland","Desert","Research sector"][(level-1)%3];}
  function populate(s){
    s.targets=Array.from({length:Math.min(9+s.level,18)},(_,i)=>target(s,i));
    s.hazards=Array.from({length:Math.min(1+Math.floor(s.level/2),5)},(_,i)=>({x:60+i*150,y:104+i*42,vx:(i%2?-1:1)*(90+s.level*12),type:"patrol"}));
    if(s.level>=2)s.hazards.push({x:780,y:GROUND-38,vy:-(100+s.level*10),type:"defense"});
    s.remaining=60;s.collected=0;s.quota=Math.min(4+s.level,12);s.combo=0;s.comboTime=0;s.sector=sector(s.level);
  }
  function create(seed=1,high=0){
    const s={seed:seed>>>0,status:"ready",score:0,high:validHigh(high),level:1,hull:3,energy:100,beam:false,ship:{x:480,y:140},invulnerable:0,elapsed:0,totalCollected:0,events:[],reason:""};
    populate(s);return s;
  }
  function validHigh(n){return Number.isSafeInteger(n)&&n>=0&&n<=MAX_SCORE?n:0;}
  function start(s){if(s.status==="ready")s.status="running";}
  function pause(s){if(s.status==="running"){s.status="paused";s.beam=false;}else if(s.status==="paused")s.status="running";}
  function finish(s,reason){s.status="over";s.reason=reason;s.beam=false;s.high=Math.max(s.high,s.score);s.events.push("over");}
  function rank(score){return score>=6000?"Sector commander":score>=2500?"Elite pilot":score>=750?"Flight specialist":"Cadet";}
  function step(s,input,dt){
    s.events=[];
    if(s.status!=="running"||!Number.isFinite(dt)||dt<=0)return s;
    dt=Math.min(dt,.05);input=input||{};
    s.elapsed+=dt;s.remaining=Math.max(0,s.remaining-dt);
    if(s.remaining<=0){finish(s,"Mission time expired.");return s;}
    s.invulnerable=Math.max(0,s.invulnerable-dt);s.comboTime=Math.max(0,s.comboTime-dt);
    if(!s.comboTime)s.combo=0;
    let dx=Number(!!input.right)-Number(!!input.left),dy=Number(!!input.down)-Number(!!input.up);
    const length=Math.hypot(dx,dy)||1;
    s.ship.x=clamp(s.ship.x+dx/length*290*dt,48,W-48);
    s.ship.y=clamp(s.ship.y+dy/length*230*dt,65,GROUND-105);
    s.beam=!!input.beam&&s.energy>0;
    if(s.beam){s.energy=Math.max(0,s.energy-30*dt);if(!s.energy)s.beam=false;}
    else if(!input.beam)s.energy=Math.min(100,s.energy+22*dt);
    for(const t of s.targets){
      const width=30+Math.max(0,t.y-s.ship.y)*.25;
      if(s.beam&&t.y>=s.ship.y+15&&Math.abs(t.x-s.ship.x)<=width){
        t.x+=clamp(s.ship.x-t.x,-100*dt,100*dt);t.y-=180*dt;t.lift+=dt;
      }else{t.y=Math.min(GROUND-14,t.y+220*dt);t.lift=0;}
    }
    const captured=s.targets.filter(t=>s.beam&&t.y>=s.ship.y+6&&t.y<=s.ship.y+28&&Math.abs(t.x-s.ship.x)<42);
    for(const t of captured){
      s.combo=s.comboTime>0?Math.min(5,s.combo+1):1;s.comboTime=4;
      s.score=Math.min(MAX_SCORE,s.score+t.value*s.combo);s.collected++;s.totalCollected++;s.events.push(t.type==="drone"?"bonus":"collect");
    }
    s.targets=s.targets.filter(t=>!captured.includes(t));
    for(const h of s.hazards){
      if(h.type==="patrol"){h.x+=h.vx*dt;if(h.x<-45)h.x=W+45;if(h.x>W+45)h.x=-45;}
      else{h.y+=h.vy*dt;if(h.y<45)h.y=GROUND-38;}
      if(s.invulnerable===0&&distance(h,s.ship)<37){s.hull--;s.invulnerable=2;s.events.push("hit");if(s.hull<=0){finish(s,"Hull integrity depleted.");return s;}}
    }
    s.high=Math.max(s.high,s.score);
    if(s.collected>=s.quota){
      s.score=Math.min(MAX_SCORE,s.score+250*s.level);s.high=Math.max(s.high,s.score);
      if(s.level>=MAX_LEVEL){finish(s,"All flight sectors cleared.");return s;}
      s.level++;s.energy=Math.min(100,s.energy+30);s.ship={x:480,y:140};s.invulnerable=1;populate(s);s.events.push("level");
    }
    return s;
  }
  root.FCFlight=Object.freeze({W,H,GROUND,MAX_SCORE,MAX_LEVEL,controls,create,start,pause,step,rank,validHigh,sector});
})(globalThis);
