import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch({channel:'chrome',headless:true});
const url='http://127.0.0.1:8765/';
try{
  for(const width of [320,768,1024,1440]){
    const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
    const page=await context.newPage(),errors=[],external=[];
    page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url))external.push(r.url());});
    await page.goto(url+'#command');
    await page.locator('.skip').focus();await page.keyboard.press('Enter');
    assert.equal(await page.evaluate(()=>document.activeElement.id),'main');
    for(const id of ['command','telemetry','archives','craft','terminal','stars','abduction']){
      await page.locator('[data-module="'+id+'"]').click();
      assert(await page.locator('#'+id+'-title').isVisible());
      assert.equal(await page.evaluate(()=>document.activeElement.id),id+'-title');
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),width+' / '+id);
      const bad=await page.locator('#'+id+' button:visible, #'+id+' input:visible, #'+id+' select:visible').evaluateAll(nodes=>nodes.filter(n=>n.getBoundingClientRect().height<43).map(n=>n.id||n.textContent));
      assert.deepEqual(bad,[]);
    }
    await page.goto(url+'#vault');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.equal(await page.locator('#vault-hint').getAttribute('aria-expanded'),'false');
    await page.locator('#vault-hint').click();assert.equal(await page.locator('#vault-hint').getAttribute('aria-expanded'),'true');
    await page.locator('#vault-answer').fill('FIRST CONTACT');await page.locator('#vault-form button').click();
    assert.equal(await page.locator('#vault-hint').getAttribute('aria-expanded'),'false');
    await page.locator('#vault-legacy summary').click();assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    await context.close();
  }
  const context=await browser.newContext();
  await context.addInitScript(()=>{if(!sessionStorage.getItem('audit-initialized')){sessionStorage.setItem('audit-initialized','1');localStorage.setItem('first-contact-abduction-high-v1','1e5');localStorage.setItem('first-contact-black-vault-v1','x'.repeat(2049));}});
  const page=await context.newPage();await page.goto(url+'#abduction');assert.equal(await page.locator('#game-high').innerText(),'0');
  await page.goto(url+'#vault');assert.equal(await page.locator('#vault-count').innerText(),'0 / 4');
  await page.evaluate(()=>{localStorage.setItem('first-contact-abduction-high-v1','900');localStorage.setItem('first-contact-black-vault-v1',JSON.stringify({version:1,solved:['relay'],discoveries:[]}));});
  await page.reload();await page.locator('#vault-reset').click();await page.locator('#vault-reset-yes').click();assert.equal(await page.evaluate(()=>localStorage.getItem('first-contact-abduction-high-v1')),'900');
  await context.close();
  console.log('Final audit browser checks passed: 320/768/1024/1440 px, skip focus, navigation focus, control sizing, legacy clue, reduced motion, no external requests, malformed storage and isolated reset.');
}finally{await browser.close();}
