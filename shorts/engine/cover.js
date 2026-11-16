// Cover / thumbnail frame for TikTok and Shorts. usage: node cover.js <episode.json> <out.png>
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const epPath = path.resolve(process.argv[2]); const ep = JSON.parse(fs.readFileSync(epPath));
const root = path.resolve(__dirname, '..'); const brand = JSON.parse(fs.readFileSync(path.join(root, 'brand/brand.json')));
const res = p => 'file://' + (fs.existsSync(path.join(path.dirname(epPath), p)) ? path.join(path.dirname(epPath), p) : path.join(root, p));
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'cover.html'));
  await p.evaluate(c => window.setup(c), { accent: brand.accent, bad: brand.bad, bg: res(ep.footage.clips[ep.cover.clip].file), cx: ep.cover.cx ?? .5,
    logo: res(ep.subject.logo), wm: res(brand.wordmark), lines: ep.cover.lines, kicker: ep.cover.kicker });
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800); await p.evaluate(() => window.fit());
  await p.screenshot({ path: process.argv[3] }); await b.close(); console.log('cover:', process.argv[3]);
})();
