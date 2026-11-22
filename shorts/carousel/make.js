// Carousel post: post.json -> 1080x1350 PNG slides. usage: node make.js posts/<slug>/post.json
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const pp = path.resolve(process.argv[2]); const P = JSON.parse(fs.readFileSync(pp)); const dir = path.dirname(pp);
const root = path.resolve(__dirname, '..'); const brand = JSON.parse(fs.readFileSync(path.join(root, 'brand/brand.json')));
const res = p => 'file://' + [path.join(dir, p), path.join(root, p)].find(f => fs.existsSync(f));
const out = path.join(root, 'out', 'carousel', P.slug); fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await pg.goto('file://' + path.join(__dirname, 'slide.html'));
  const cfg = { ...P, brand, logo: res(P.logo), wordmark: res(brand.watermark) };
  for (const [i, s] of P.slides.entries()) {
    await pg.evaluate(([c, s, i, n]) => window.setup(c, s, i, n), [cfg, { ...s, bg: res(s.bg) }, i, P.slides.length]);
    await pg.evaluate(() => document.fonts.ready); await pg.waitForFunction(() => document.getElementById('bg').complete);
    await pg.waitForTimeout(250); await pg.evaluate(() => window.fit());
    const f = path.join(out, `${String(i + 1).padStart(2, '0')}.png`); await pg.screenshot({ path: f }); console.log(f);
  }
  await b.close();
})();
