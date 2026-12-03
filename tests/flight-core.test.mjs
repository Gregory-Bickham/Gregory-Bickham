import test from 'node:test';
import assert from 'node:assert/strict';
import '../site/flight-core.js';
const F=globalThis.FCFlight;
const running=()=>{const s=F.create(42);F.start(s);s.hazards=[];return s;};
test('seeded mission is reproducible and starts only explicitly',()=>{
  const a=F.create(42),b=F.create(42);
  assert.deepEqual(a,b);F.step(a,{right:true},.05);assert.equal(a.ship.x,480);F.start(a);assert.equal(a.status,'running');
});
test('movement and diagonal normalization remain bounded',()=>{
  const a=running(),b=running();F.step(a,{right:true},.05);F.step(b,{right:true,down:true},.05);
  assert(b.ship.x<a.ship.x);
  for(let i=0;i<200;i++)F.step(a,{right:true,down:true},.05);
  assert.equal(a.ship.x,F.W-48);assert.equal(a.ship.y,F.GROUND-105);
});
test('beam drains, cannot run empty, and recharges on release',()=>{
  const s=running();s.energy=1;F.step(s,{beam:true},.05);assert.equal(s.energy,0);assert.equal(s.beam,false);
  F.step(s,{beam:true},.05);assert.equal(s.energy,0);F.step(s,{},.05);assert(s.energy>0);
  s.energy=99.9;F.step(s,{},.05);assert.equal(s.energy,100);
});
test('targets are collected only in the active beam; combos and bonuses score',()=>{
  const s=running();s.targets=[{x:480,y:166,type:'cattle',value:100,lift:0},{x:480,y:166,type:'drone',value:250,lift:0},{x:800,y:166,type:'cattle',value:100,lift:0}];
  F.step(s,{},.01);assert.equal(s.score,0);
  F.step(s,{beam:true},.05);assert.equal(s.score,600);assert.equal(s.totalCollected,2);assert.equal(s.targets.length,1);assert.deepEqual(s.events,['collect','bonus']);
});
test('released targets fall and an expired combo resets',()=>{
  const s=running();s.targets=[{x:480,y:250,type:'cattle',value:100,lift:0}];F.step(s,{beam:true},.05);assert(s.targets[0].y<250);
  const y=s.targets[0].y;F.step(s,{},.05);assert(s.targets[0].y>y);s.combo=4;s.comboTime=.01;F.step(s,{},.05);assert.equal(s.combo,0);
});
test('patrol collision decreases hull and temporary protection prevents duplicate hits',()=>{
  const s=running();s.hazards=[{x:480,y:140,type:'patrol',vx:0}];F.step(s,{},.05);assert.equal(s.hull,2);assert(s.events.includes('hit'));F.step(s,{},.05);assert.equal(s.hull,2);
  s.hull=1;s.invulnerable=0;F.step(s,{},.05);assert.equal(s.status,'over');assert.equal(s.hull,0);
});
test('quota advances through environments with difficulty and bonus',()=>{
  const s=running();s.collected=s.quota;F.step(s,{},.01);
  assert.equal(s.level,2);assert.equal(s.sector,'Desert');assert.equal(s.remaining,60);assert(s.hazards.some(h=>h.type==='defense'));assert.equal(s.score,250);
  s.collected=s.quota;s.hazards=[];F.step(s,{},.01);assert.equal(s.sector,'Research sector');assert.equal(s.level,3);
});
test('pause freezes all game time and motion; resume permits updates',()=>{
  const s=running();F.pause(s);const old=JSON.stringify(s);F.step(s,{right:true,beam:true},.05);assert.equal(JSON.stringify(s),old);F.pause(s);F.step(s,{right:true},.05);assert(s.ship.x>480);
});
test('timer expiry and maximum sector end the mission',()=>{
  const s=running();s.remaining=.01;F.step(s,{},.05);assert.equal(s.status,'over');assert.equal(s.remaining,0);
  const a=running();a.level=F.MAX_LEVEL;a.collected=a.quota;F.step(a,{},.05);assert.equal(a.status,'over');assert(a.reason.includes('cleared'));
});
test('high scores and ranks are bounded and validated',()=>{
  for(const n of [-1,NaN,Infinity,1.1,F.MAX_SCORE+1,'500'])assert.equal(F.validHigh(n),0);
  assert.equal(F.create(1,900).high,900);const s=running();s.score=F.MAX_SCORE;s.collected=s.quota;F.step(s,{},.05);assert.equal(s.score,F.MAX_SCORE);assert.equal(s.high,F.MAX_SCORE);assert.equal(F.rank(6000),'Sector commander');
});
