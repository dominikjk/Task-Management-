// Text + mock-up layer, frame by frame, as transparent PNGs.
// usage: node render.js <timeline.json> <outdir> <scale 0.5|1> [t0] [t1] [workers]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [tlPath, out] = [process.argv[2], process.argv[3]];
const scale = +(process.argv[4] || 1), t0 = +(process.argv[5] || 0), t1 = +(process.argv[6] || 1e9), workers = +(process.argv[7] || 4);
const TL = JSON.parse(fs.readFileSync(tlPath)); const fps = TL.fps;
fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const f0 = Math.round(t0 * fps), f1 = Math.min(Math.round(t1 * fps), Math.round(TL.dur * fps));
  const frames = []; for (let f = f0; f < f1; f++) frames.push(f);
  let next = 0;
  async function worker() {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale });
    await p.goto('file://' + path.resolve(__dirname, 'overlay.html'));
    await p.evaluate(async () => { await document.fonts.load('italic 900 80px Montserrat'); await document.fonts.load('80px "Noto Color Emoji"', '💀'); await document.fonts.ready; });
    await p.evaluate(tl => window.setTL(tl), TL); await p.waitForTimeout(400);
    while (next < frames.length) {
      const f = frames[next++];
      await p.evaluate(t => window.render(t), f / fps);
      await p.screenshot({ path: `${out}/${String(f).padStart(5, '0')}.png`, omitBackground: true });
    }
  }
  await Promise.all(Array.from({ length: workers }, worker)); await b.close();
})();
