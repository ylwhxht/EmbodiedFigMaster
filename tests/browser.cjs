// Round-trip a genuine figure through the generated local editor.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const build = require('../embodied-figmaster/scripts/editor.cjs');

async function test() {
  const root = path.resolve(__dirname, '..');
  const dir = path.join(root, 'build', 'smoke');
  fs.mkdirSync(dir, {recursive:true});
  const standalone = path.join(dir, 'edit.html');
  const sample = path.join(root, 'build', 'review-probe.svg');
  build(standalone, [sample, path.join(root, 'build', 'clearance.svg')]);
  const browser = await chromium.launch({
    headless:true, executablePath: process.env.CHROME_PATH || undefined
  });
  try {
    const page = await browser.newPage({viewport:{width:1400,height:910}});
    page.setDefaultTimeout(12000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route(/^https?:/, async route => {
      errors.push('Unexpected network request');
      await route.abort();
    });
    await page.goto(pathToFileURL(standalone).href);
    const tabs = page.locator('#tabs button');
    assert.equal(await tabs.count(), 2);
    await tabs.last().click();
    const svg = page.locator('#board svg');
    assert.equal(await svg.locator('#chosen-route text').textContent(), 'B');
    assert.equal(await svg.locator('#load-A, #load-B').count(), 2);
    const title = svg.locator('#task text').first();
    const original = await title.textContent();
    await title.click({force:true});
    const part = page.locator('.part input').first();
    await part.fill('Round trip');
    await part.press('Tab');
    assert.match(await title.textContent(), /Round trip/);
    const [file] = await Promise.all([
      page.waitForEvent('download'), page.locator('#save').click()
    ]);
    const copy = path.join(dir, 'round-trip.svg');
    await file.saveAs(copy);
    await page.locator('#undo').click();
    assert.equal(await title.textContent(), original);
    await page.locator('#svgFile').setInputFiles(copy);
    await svg.getByText('Round trip', {exact:true}).first().waitFor({state:'attached'});
    assert.equal(await svg.locator('#chosen-route text').textContent(), 'B');
    assert.equal(await svg.locator('#load-A, #load-B').count(), 2);
    assert.deepEqual(errors, []);
    console.log('Offline edit, export, undo and re-open passed.');
  } finally {
    await browser.close();
  }
}
test().catch(e => {console.error(e); process.exitCode = 1});
