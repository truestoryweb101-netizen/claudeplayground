// Sweep a published (or preview) site with headless Chromium and print one JSON line per page.
// Usage: PW_EXE=<chrome> node sweep.js <baseUrl> <width> <pathsFile> [concurrency]
// pathsFile: one path per line ("/" for the home page). No site address is kept in this file.
const { chromium } = require('playwright-core');
const fs = require('fs');

const [base, widthArg, pathsFile, concArg] = process.argv.slice(2);
const width = parseInt(widthArg || '1440', 10);
const conc = parseInt(concArg || '4', 10);
const paths = fs.readFileSync(pathsFile, 'utf8').split('\n').map((s) => s.trim()).filter(Boolean);

async function checkPage(ctx, p) {
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e).slice(0, 120)));
  const out = { path: p };
  try {
    const url = base.replace(/\/$/, '') + (p === '/' ? '' : p);
    const resp = await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    out.status = resp ? resp.status() : 0;
    await page.waitForTimeout(2500);
    // scroll through the page so lazy images load
    await page.evaluate(async () => {
      const h = document.documentElement.scrollHeight;
      for (let y = 0; y < h; y += 900) {
        window.scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 120));
      }
      window.scrollTo(0, 0);
    });
    await page.waitForTimeout(1200);
    const m = await page.evaluate(() => {
      const q = (s) => Array.from(document.querySelectorAll(s));
      const h1 = q('h1').map((e) => e.innerText.trim()).filter(Boolean);
      const imgs = q('img');
      const broken = imgs.filter((i) => i.complete && i.currentSrc && i.naturalWidth === 0).length;
      const body = document.body.innerText;
      const tables = q('table');
      const rows = q('table tr').length;
      const visTables = tables.filter((t) => t.getBoundingClientRect().height > 0).length;
      const pdf = q('a[href*=".pdf"]').map((a) => a.href);
      const prodLinks = q('a[href*="/produtos-1/"]').map((a) => a.getAttribute('href'));
      const scrollers = q('*').filter((e) => e.scrollWidth > e.clientWidth + 4 && getComputedStyle(e).overflowX === 'auto').length;
      return {
        title: document.title,
        h1: h1.slice(0, 2),
        h1n: h1.length,
        docW: document.documentElement.scrollWidth,
        innerW: window.innerWidth,
        height: document.documentElement.scrollHeight,
        imgs: imgs.length,
        broken: broken,
        tables: visTables,
        rows: rows,
        pdf: Array.from(new Set(pdf)),
        prodLinks: prodLinks.length,
        prodLinkSample: prodLinks[0] || '',
        scrollers: scrollers,
        forms: q('form').length,
        inputs: q('form input, form textarea').length,
        odd: /undefined|\[object Object\]|NaN/.test(body),
        words: body.split(/\s+/).length,
        lang: document.documentElement.lang
      };
    });
    Object.assign(out, m);
  } catch (e) {
    out.err = String(e).slice(0, 160);
  }
  out.jsErrors = errors.length;
  if (errors.length) {
    out.jsErr0 = errors[0];
  }
  await page.close();
  return out;
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.PW_EXE, args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: width, height: width < 600 ? 844 : 900 },
    isMobile: width < 600,
    hasTouch: width < 600,
    userAgent: width < 600
      ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
      : undefined
  });
  const queue = paths.slice();
  const results = [];
  async function worker() {
    while (queue.length) {
      const p = queue.shift();
      const r = await checkPage(ctx, p);
      results.push(r);
      console.log(JSON.stringify(r));
    }
  }
  await Promise.all(Array.from({ length: conc }, worker));
  // every PDF once
  const pdfs = Array.from(new Set(results.flatMap((r) => r.pdf || [])));
  const bad = [];
  for (const u of pdfs) {
    try {
      const res = await ctx.request.head(u, { timeout: 30000 });
      if (res.status() !== 200) {
        bad.push(res.status() + ' ' + u);
      }
    } catch (e) {
      bad.push('ERR ' + u);
    }
  }
  console.log(JSON.stringify({ summary: true, pages: results.length, pdfsChecked: pdfs.length, pdfsBad: bad }));
  await browser.close();
})();
