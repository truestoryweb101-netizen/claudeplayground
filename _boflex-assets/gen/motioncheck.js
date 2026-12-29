// Check scroll entrances on a preview or published site with headless Chromium.
// Usage: PW_EXE=<chrome> node motioncheck.js <baseUrl> <width> <pathsFile> [concurrency]
// For each page: how many elements start hidden (waiting to enter), how many are still not fully
// visible after scrolling through the page (must be 0), horizontal overflow and JS errors.
const { chromium } = require('playwright-core');
const fs = require('fs');

const [base, widthArg, pathsFile, concArg] = process.argv.slice(2);
const width = parseInt(widthArg || '1440', 10);
const conc = parseInt(concArg || '3', 10);
const paths = fs.readFileSync(pathsFile, 'utf8').split('\n').map((s) => s.trim()).filter(Boolean);

// only what sits inside an entrance wrapper: the menu and the buttons keep hidden parts of their own
const scan = () => {
  const out = [];
  for (const el of document.querySelectorAll('interact-element, interact-element *')) {
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;
    const cs = getComputedStyle(el);
    if (parseFloat(cs.opacity) < 0.99 || cs.visibility === 'hidden') out.push((el.className && String(el.className).split(' ')[0]) || el.tagName);
  }
  return Array.from(new Set(out));
};

async function checkPage(ctx, p) {
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e).slice(0, 120)));
  const out = { path: p };
  try {
    const url = base.replace(/\/$/, '') + (p === '/' ? '' : p);
    const resp = await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    out.status = resp ? resp.status() : 0;
    await page.waitForTimeout(600);
    out.wrappers = await page.evaluate(() => document.querySelectorAll('interact-element').length);
    const early = await page.evaluate(scan);
    out.hiddenAtStart = early.length;
    await page.waitForTimeout(2500);
    out.height = await page.evaluate(async () => {
      const h = document.documentElement.scrollHeight;
      const step = Math.round(window.innerHeight * 0.6);
      for (let y = 0; y <= h; y += step) {
        window.scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 180));
      }
      return h;
    });
    await page.waitForTimeout(2000);
    const late = await page.evaluate(scan);
    out.stillHidden = late.slice(0, 12);
    out.overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    out.jsErrors = errors.slice(0, 3);
  } catch (e) {
    out.error = String(e).slice(0, 200);
  }
  await page.close();
  return out;
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.PW_EXE, args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width, height: width < 600 ? 800 : 900 }, isMobile: width < 600 });
  const queue = paths.slice();
  const results = [];
  await Promise.all(Array.from({ length: conc }, async () => {
    while (queue.length) {
      const r = await checkPage(ctx, queue.shift());
      results.push(r);
      console.log(JSON.stringify(r));
    }
  }));
  await browser.close();
  const bad = results.filter((r) => r.error || r.status !== 200 || (r.stillHidden || []).length || r.overflow > 1 || (r.jsErrors || []).length);
  console.log('SUMMARY pages ' + results.length + ' bad ' + bad.length + ' startHiddenTotal ' + results.reduce((a, r) => a + (r.hiddenAtStart || 0), 0));
})();
