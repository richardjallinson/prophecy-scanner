// usage: node tools/render.js   (run from the repository folder; reads data.json, writes meter.png, meter-og.png)
// add --icons to also regenerate icon-192.png, icon-512.png, apple-touch-icon.png
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
// Saves the pictures with 256 colours, about 80% smaller with no visible difference, so each scan adds far less to
// the repository. Needs Python's Pillow (pip install pillow); without it the full-size pictures are kept.
function shrink(files) {
  const py = 'import sys, os\nfrom PIL import Image\nfor f in sys.argv[1:]:\n    t = f + ".tmp"\n    Image.open(f).convert("RGB").quantize(256).save(t, format="PNG", optimize=True)\n    os.replace(t, f) if os.path.getsize(t) < os.path.getsize(f) else os.remove(t)\n';
  try { require('child_process').execFileSync('python3', ['-c', py, ...files], {stdio: 'pipe', timeout: 60000}); }
  catch (e) { console.error('pictures kept at full size; to shrink them: pip install pillow'); }
}
const data = JSON.parse(fs.readFileSync(path.join(root, 'data.json'), 'utf8'));
const r = (data.readings || []).filter(x => x.at && !isNaN(Number(x.reading))).sort((a, b) => String(a.at).localeCompare(String(b.at)));
if (!r.length) { console.error('no readings'); process.exit(1); }
const last = r[r.length - 1], lastN = Number(last.reading);
const prev = [...r].reverse().find(x => Number(x.reading) !== lastN);
const delta = prev ? (lastN > Number(prev.reading) ? '↑ ' : '↓ ') + Math.abs(lastN - Number(prev.reading)) + (Math.abs(lastN - Number(prev.reading)) === 1 ? ' pt' : ' pts') : 'Held';
const since = prev ? 'toward ' + (lastN > Number(prev.reading) ? '2027' : '2028') + ', since ' + (prev.day || prev.label) : 'no change yet';
const now = new Date(), today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
const lean = lastN === 50 ? {pct: '50%', label: 'even between the windows'} : lastN > 50 ? {pct: lastN + '%', label: 'lean toward August 2027'} : {pct: (100 - lastN) + '%', label: 'lean toward September 2028'};
const count = (() => {
  const D = (y, m, d) => Date.UTC(y, m - 1, d);
  for (const [a, b, lbl, name] of [[D(2027, 8, 14), D(2027, 8, 30), 'Aug 14, 2027 (11 Av)', '2027 window (11–27 Av)'], [D(2028, 9, 2), D(2028, 9, 18), 'Sep 2, 2028 (11 Elul)', '2028 window (11–27 Elul)']]) {
    if (today < a) return {big: String(Math.round((a - today) / 864e5)), label: 'days to ' + lbl};
    if (today <= b) return {big: 'Open', label: name + ' open now'};
  }
  return {big: 'Closed', label: 'both windows have passed'};
})();
const days = count.big;
let factors = last.factors || [];
if (typeof factors === 'string') { try { factors = JSON.parse(factors); } catch { factors = []; } }
const info = {reading: lastN, pct: lean.pct, lean: lean.label, daysLabel: count.label, delta, since, days, updated: last.day || last.label || '', factors: factors.map(f => ({name: f.name, direction: f.direction, changed: f.changed === true || f.changed === 'true'}))};
const hash = '#' + encodeURIComponent(JSON.stringify(info));
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1080, height: 1350}, deviceScaleFactor: 1});
  await p.goto('file://' + path.join(__dirname, 'meter.html') + hash); await p.waitForTimeout(300);
  await p.locator('#u').screenshot({path: path.join(root, 'meter.png')});
  const o = await b.newPage({viewport: {width: 1200, height: 630}, deviceScaleFactor: 1});
  await o.goto('file://' + path.join(__dirname, 'og.html') + hash); await o.waitForTimeout(300);
  await o.screenshot({path: path.join(root, 'meter-og.png')});
  if (process.argv.includes('--icons')) {
    const i = await b.newPage({viewport: {width: 512, height: 512}});
    await i.goto('file://' + path.join(__dirname, 'icon.html'));
    for (const [name, size] of [['icon-512.png', 512], ['icon-192.png', 192], ['apple-touch-icon.png', 180]]) {
      await i.setViewportSize({width: 512, height: 512});
      const buf = await i.locator('#i').screenshot();
      const s = await b.newPage({viewport: {width: size, height: size}});
      await s.setContent(`<body style="margin:0"><img src="data:image/png;base64,${buf.toString('base64')}" width="${size}" height="${size}" style="display:block">`);
      await s.screenshot({path: path.join(root, name)}); await s.close();
    }
  }
  await b.close();
  shrink(['meter.png', 'meter-og.png'].map(f => path.join(root, f)));
  console.log('rendered', lean.pct, lean.label, delta, since, days, count.label);
})();
