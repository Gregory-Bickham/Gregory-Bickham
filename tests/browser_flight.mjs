import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
  for(const width of [320,390,1440]){
    const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
    const page=await context.newPage();const errors=[],external=[];
    page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('http://127.0.0.1:8765/'))external.push(r.url());});
    await page.goto('http://127.0.0.1:8765/#abduction');
    await page.locator('#game-console').waitFor({state:'visible'});
    assert.equal(await page.locator('[data-module="abduction"]').getAttribute('aria-current'),'location');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.equal(await page.locator('#game-sound').getAttribute('aria-pressed'),'false');
    await page.locator('#game-start').click();
    await page.keyboard.down('Space');
    await page.waitForFunction(()=>document.querySelector('#game-energy').value<98);
    await page.keyboard.up('Space');
    await page.keyboard.press('p');
    assert.equal(await page.locator('#game-pause').innerText(),'Resume');
    const energy=await page.locator('#game-energy').evaluate(e=>e.value);
    await page.waitForTimeout(120);
    assert.equal(await page.locator('#game-energy').evaluate(e=>e.value),energy);
    await page.locator('#game-pause').click();
    const beam=page.locator('[data-flight="beam"]');await beam.scrollIntoViewIfNeeded();
    const box=await beam.boundingBox();await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();
    await page.waitForFunction(()=>document.querySelector('#game-energy').value<95);
    await page.mouse.up();assert.equal(await beam.getAttribute('aria-pressed'),'false');
    await page.locator('[data-module="command"]').click();
    await page.locator('[data-module="abduction"]').click();
    assert.equal(await page.locator('#game-pause').innerText(),'Resume');
    await page.locator('#game-restart').click();
    assert.equal(await page.locator('#game-score').innerText(),'0');
    assert.equal(await page.locator('#game-energy').evaluate(e=>e.value),100);
    await page.locator('[data-module="terminal"]').click();await page.locator('#terminal-input').fill('abduct');await page.locator('#terminal-form button').click();
    assert(await page.locator('#abduction-title').isVisible());
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    await context.close();
  }
  const c=await browser.newContext();
  await c.addInitScript(()=>localStorage.setItem('first-contact-abduction-high-v1','3210'));
  const p=await c.newPage();await p.goto('http://127.0.0.1:8765/#abduction');
  assert.equal(await p.locator('#game-high').innerText(),'3210');await p.locator('#game-clear').click();
  assert.equal(await p.locator('#game-high').innerText(),'0');assert.equal(await p.evaluate(()=>localStorage.getItem('first-contact-abduction-high-v1')),null);
  await c.close();
  const denied=await browser.newContext();await denied.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw Error('unavailable')}}));
  const q=await denied.newPage();await q.goto('http://127.0.0.1:8765/#abduction');assert((await q.locator('#game-storage').innerText()).includes('unavailable'));await q.locator('#game-start').click();assert((await q.locator('#game-status').innerText()).includes('Mission active'));await denied.close();
  console.log('Flight browser checks passed: responsive layout, keyboard and pointer beam, pause, module isolation, reset, terminal launch, local high score and unavailable storage.');
}finally{await browser.close();}
