// Collect every link of the given pages and check that each distinct internal URL answers 200.
// Usage: PW_EXE=<chrome> node linkcheck.js <baseUrl> <pathsFile> [pathsFile2]
const { chromium } = require('playwright-core');
const fs = require('fs');
const B = process.argv[2].replace(/\/$/, '');
const paths = process.argv.slice(3).flatMap((f) => fs.readFileSync(f, 'utf8').split('\n').map((s) => s.trim()).filter(Boolean));
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.PW_EXE, args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const found = {};
  const queue = paths.slice();
  async function worker() {
    while (queue.length) {
      const p = queue.shift();
      const page = await ctx.newPage();
      try {
        await page.goto(B + (p === '/' ? '' : p), { waitUntil: 'load', timeout: 60000 });
        await page.waitForTimeout(3000);
        const links = await page.evaluate(() => Array.from(document.querySelectorAll('a[href]')).map((a) => a.href));
        for (const l of links) {
          if (!/^https?:/.test(l)) continue;
          const u = l.split('#')[0].split('?')[0];
          if (!found[u]) found[u] = p;
        }
      } catch (e) {
        console.log('LOADERR ' + p + ' ' + String(e).slice(0, 100));
      }
      await page.close();
    }
  }
  await Promise.all(Array.from({ length: 6 }, worker));
  const urls = Object.keys(found);
  const bad = [];
  const ext = [];
  const q2 = urls.slice();
  async function w2() {
    while (q2.length) {
      const u = q2.shift();
      const internal = u.indexOf(B) === 0;
      if (!internal && !/usrfiles|wixstatic/.test(u)) { ext.push(u); continue; }
      try {
        const r = await ctx.request.get(u, { timeout: 40000, maxRedirects: 5 });
        if (r.status() !== 200) bad.push(r.status() + ' ' + u + '  (on ' + found[u] + ')');
      } catch (e) {
        bad.push('ERR ' + u + '  (on ' + found[u] + ')');
      }
    }
  }
  await Promise.all(Array.from({ length: 6 }, w2));
  console.log(JSON.stringify({ pages: paths.length, distinctLinks: urls.length, internalChecked: urls.length - ext.length, bad: bad, external: ext }, null, 1));
  await browser.close();
})();
