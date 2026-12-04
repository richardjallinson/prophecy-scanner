function drawDial(box, reading) {
  const NS = 'http://www.w3.org/2000/svg', W = 900, H = 470, cx = 450, cy = 470, R = 330, A = 62 * Math.PI / 180;
  const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('viewBox', `0 0 ${W} ${H}`); box.append(svg);
  const el = (n, a) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); svg.append(e); return e; };
  const ang = p => -A + (100 - p) / 100 * 2 * A, pt = (a, r) => [cx + r * Math.sin(a), cy - r * Math.cos(a)];
  const arc = (a0, a1) => { const [x0, y0] = pt(a0, R), [x1, y1] = pt(a1, R); return `M${x0},${y0} A${R},${R} 0 0 1 ${x1},${y1}`; };
  el('path', {d: arc(-A, 0), stroke: '#2148b8', 'stroke-width': 14, fill: 'none'}); el('path', {d: arc(0, A), stroke: '#4f5560', 'stroke-width': 14, fill: 'none'});
  for (let p = 0; p <= 100; p += 5) { const a = ang(p), mj = p % 25 === 0, end = p === 0 || p === 100; const [x1, y1] = pt(a, R - 12), [x2, y2] = pt(a, R - (end ? 70 : mj ? 58 : 38)); el('line', {x1, y1, x2, y2, stroke: '#1b1b1b', 'stroke-width': mj ? 5 : 2.5}); }
  const t = (x, y, s, txt, o = {}) => { const e = el('text', {x, y, 'text-anchor': o.anchor || 'middle', 'font-size': s, 'font-weight': o.w || 500, fill: o.fill || '#1b1b1b', 'font-family': 'Helvetica Neue, Arial, Liberation Sans, sans-serif'}); e.textContent = txt; };
  t(70, 92, 62, '2027', {anchor: 'start', w: 700, fill: '#6b8fd6'}); t(70, 130, 26, 'Aug 14–30', {anchor: 'start', fill: '#6a6a6a', w: 400});
  t(830, 92, 62, '2028', {anchor: 'end', w: 700, fill: '#3d434d'}); t(830, 130, 26, 'Sep 2–18', {anchor: 'end', fill: '#3d434d', w: 400});
  t(cx, 120, 32, '50/50'); t(185, 400, 34, '2027 lean', {w: 400}); t(715, 400, 34, '2028 lean', {w: 400});
  const a = ang(reading), [tx, ty] = pt(a, R - 8), [mx, my] = pt(a, R - 115);
  el('line', {x1: cx, y1: cy, x2: mx, y2: my, stroke: '#121212', 'stroke-width': 5, 'stroke-linecap': 'round'});
  el('line', {x1: mx, y1: my, x2: tx, y2: ty, stroke: '#d42a1e', 'stroke-width': 6, 'stroke-linecap': 'round'});
  el('circle', {cx, cy, r: 10, fill: '#121212'});
}
