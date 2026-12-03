import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch({channel:'chrome',headless:true});
const url='http://127.0.0.1:8765/';
try{
  for(const width of [320,390,1440]){
    const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
    const page=await context.newPage(),errors=[],external=[];
    page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(url))external.push(r.url());});
    await page.goto(url+'#terminal');
    assert.equal(await page.locator('[data-module="vault"]').count(),0);
    await page.locator('#terminal-input').fill('help');await page.locator('#terminal-form button').click();
    assert(!(await page.locator('#terminal-output').innerText()).includes('blackvault'));
    await page.locator('#terminal-input').fill('blackvault');await page.locator('#terminal-form button').click();
    await page.locator('#vault-title').waitFor({state:'visible'});
    assert.equal(await page.locator('#vault-discoveries').innerText(),'1 / 3');
    assert.equal(await page.locator('#vault-count').innerText(),'0 / 4');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    const answer=page.locator('#vault-answer'),submit=page.locator('#vault-form button');
    await answer.fill('<img src=x onerror=alert(1)>');await submit.click();
    assert((await page.locator('#vault-feedback').innerText()).includes('Signal mismatch'));assert.equal(await page.locator('#vault-feedback img').count(),0);
    await page.locator('#vault-hint').click();assert(await page.locator('#vault-hint-text').isVisible());
    await answer.fill(' first  contact ');await submit.click();assert.equal(await page.locator('#vault-count').innerText(),'1 / 4');
    await page.locator('#glyph-reference summary').click();assert.equal(await page.locator('#glyph-grid>div').count(),26);
    await answer.fill('THE VAULT');await submit.click();assert.equal(await page.locator('#vault-count').innerText(),'2 / 4');
    await page.locator('[data-module="stars"]').click();await page.locator('#destination').selectOption('anomaly');
    assert((await page.locator('#destination-report').innerText()).includes('EMERALD SIGNAL'));
    await page.goto(url+'#vault');assert.equal(await page.locator('#vault-discoveries').innerText(),'2 / 3');
    assert.equal(await page.locator('#vault-count').innerText(),'2 / 4');
    await answer.fill('EMERALD SIGNAL');await submit.click();await answer.fill('THE TECHNOLOGY IS OUT THERE');await submit.click();
    assert.equal(await page.locator('#vault-count').innerText(),'4 / 4');assert.equal(await page.locator('#vault-clearance').innerText(),'First Contact director');
    assert.equal(await page.locator('#vault-dossiers details').count(),4);assert(await page.locator('#vault-form').isHidden());
    await page.locator('#vault-dossiers summary').last().click();assert((await page.locator('#vault-dossiers').innerText()).includes('FINAL TRANSMISSION'));
    await page.reload();assert.equal(await page.locator('#vault-count').innerText(),'4 / 4');
    await page.locator('#vault-reset').click();await page.locator('#vault-reset-no').click();assert.equal(await page.locator('#vault-count').innerText(),'4 / 4');
    await page.locator('#vault-reset').click();await page.locator('#vault-reset-yes').click();assert.equal(await page.locator('#vault-count').innerText(),'0 / 4');
    assert.equal(await page.evaluate(()=>localStorage.getItem('first-contact-black-vault-v1')),null);
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);await context.close();
  }
  const ctx=await browser.newContext();const p=await ctx.newPage();await p.goto(url+'#command');await p.locator('#command-title').focus();
  for(const k of ['ArrowUp','ArrowUp','ArrowDown','ArrowDown','ArrowLeft','ArrowRight','ArrowLeft','ArrowRight','b','a'])await p.keyboard.press(k);
  await p.locator('#vault-title').waitFor({state:'visible'});assert.equal(await p.locator('#vault-discoveries').innerText(),'1 / 3');
  await p.locator('[data-module="terminal"]').click();await p.locator('#terminal-input').focus();
  for(const k of ['ArrowUp','ArrowUp','ArrowDown','ArrowDown','ArrowLeft','ArrowRight','ArrowLeft','ArrowRight','b','a'])await p.keyboard.press(k);
  assert(await p.locator('#terminal-title').isVisible());await ctx.close();
  const denied=await browser.newContext();await denied.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw Error('unavailable')}}));const q=await denied.newPage();await q.goto(url+'#vault');assert((await q.locator('#vault-storage').innerText()).includes('unavailable'));await q.locator('#vault-answer').fill('FIRST CONTACT');await q.locator('#vault-form button').click();assert.equal(await q.locator('#vault-count').innerText(),'1 / 4');await denied.close();
  console.log('Vault browser checks passed: hidden entry, all four puzzles, 26 glyphs, cross-module clue, persistence, reset, Konami, input isolation, unavailable storage, 320/390/1440 px.');
}finally{await browser.close();}
