const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [specP, out, scale, page] = [process.argv[2], process.argv[3], +(process.argv[4] || 1), process.argv[5] || 'overlay.html'];
const S = JSON.parse(fs.readFileSync(specP)); fs.mkdirSync(out, { recursive: true });
(async () => { const b = await chromium.launch(); const n = Math.round(S.total * S.fps); let next = 0;
  await Promise.all([0, 1, 2, 3].map(async () => { const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale });
    await p.goto('file://' + path.join(__dirname, page)); await p.evaluate(async () => { await document.fonts.load('italic 900 80px Montserrat'); await document.fonts.load('80px "Noto Color Emoji"', '💀'); await document.fonts.ready; }); await p.waitForTimeout(200); await p.evaluate(s => window.setS(s), S.spec);
    while (next < n) { const f = next++; await p.evaluate(t => window.render(t), f / S.fps);
      await p.screenshot({ path: `${out}/${String(f).padStart(5, '0')}.png`, omitBackground: true }); } }));
  await b.close(); })();
