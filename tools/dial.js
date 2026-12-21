// Covenant Meter dial (same drawing as the app). drawDial(box, reading) puts the SVG in box.
const DW = 900, DH = 470, CX = 450, CY = 470, R = 330, A = 62 * Math.PI / 180;
const ang = p => -A + (100 - Math.max(0, Math.min(100, p))) / 100 * 2 * A;
const pt = (a, r) => [CX + r * Math.sin(a), CY - r * Math.cos(a)];
function dialSVG(reading) {
    const pa = f => -A + f * 2 * A;
    const arcF = (f0, f1, r, c, w) => { const [x0, y0] = pt(pa(f0), r), [x1, y1] = pt(pa(f1), r); return `<path d="M${x0},${y0} A${r},${r} 0 0 1 ${x1},${y1}" stroke="${c}" stroke-width="${w}" fill="none"/>`; };
    let s = [[0, .15, '#d23a2c'], [.15, .30, '#e3b21c'], [.30, .70, '#2e9d4f'], [.70, .85, '#e3b21c'], [.85, 1, '#d23a2c']].map(([a, b, c]) => arcF(a, b, R, c, 20)).join('') + arcF(0, 1, R - 11, '#2a2a2a', 2.5);
    for (let p = 0; p <= 100; p += 5) {
      const a = ang(p), major = p % 25 === 0;
      const [x1, y1] = pt(a, R - 11), [x2, y2] = pt(a, R - (major ? 52 : 34));
      s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#1a1a1a" stroke-width="${major ? 5 : 2.5}"/>`;
    }
    // The ceiling: the needle stops at 95 until a covenant is signed.
    { const ca = ang(95), [cx1, cy1] = pt(ca, R + 15), [cx2, cy2] = pt(ca, R - 13), [tx, ty] = pt(ca, R + 40);
      s += `<line x1="${cx1}" y1="${cy1}" x2="${cx2}" y2="${cy2}" stroke="#14306a" stroke-width="7" stroke-linecap="round"/><text x="${tx}" y="${ty + 8}" font-size="24" font-weight="700" fill="#14306a" text-anchor="middle" font-family="Helvetica Neue, Arial, Liberation Sans, sans-serif">95</text>`; }
    const F = 'font-family="Helvetica Neue, Arial, Liberation Sans, sans-serif"', SF = 'font-family="Libre Baskerville, Baskerville, Georgia, Times New Roman, serif"';
    [[100, '100'], [75, '75'], [25, '75'], [0, '100']].forEach(([p, t]) => { const [x, y] = pt(ang(p), R - 92); s += `<text x="${x}" y="${y + 13}" font-size="38" font-weight="500" fill="#1a1a1a" text-anchor="middle" ${F}>${t}</text>`; });
    s += `<text x="${CX}" y="${CY - R - 24}" font-size="38" font-weight="500" fill="#1a1a1a" text-anchor="middle" ${F}>50</text>
      <text x="64" y="94" font-size="64" font-weight="700" fill="#14306a" ${SF}>2027</text>
      <text x="64" y="134" font-size="29" font-weight="600" fill="#2b2620" ${F}>Aug 14–30</text>
      <text x="64" y="166" font-size="24" font-weight="500" fill="#5a5146" ${F}>11–27 Av</text>
      <text x="64" y="198" font-size="26" font-weight="700" fill="#1747a8" ${F}>Aug 16</text>
      <text x="64" y="224" font-size="21" font-weight="600" fill="#1747a8" ${F}>(Highlight)</text>
      <text x="836" y="94" font-size="64" font-weight="700" fill="#14306a" text-anchor="end" ${SF}>2028</text>
      <text x="836" y="134" font-size="29" font-weight="600" fill="#2b2620" text-anchor="end" ${F}>Sep 2–18</text>
      <text x="836" y="166" font-size="24" font-weight="500" fill="#5a5146" text-anchor="end" ${F}>11–27 Elul</text>
      <text x="836" y="198" font-size="26" font-weight="700" fill="#1747a8" text-anchor="end" ${F}>Sep 4</text>
      <text x="836" y="224" font-size="21" font-weight="600" fill="#1747a8" text-anchor="end" ${F}>(Highlight)</text>`;
    const deg = ang(reading) * 180 / Math.PI;
    s += `<g transform="rotate(${deg} ${CX} ${CY})"><line x1="${CX}" y1="${CY}" x2="${CX}" y2="${CY - R + 115}" stroke="#121212" stroke-width="5" stroke-linecap="round"/><line x1="${CX}" y1="${CY - R + 115}" x2="${CX}" y2="${CY - R + 8}" stroke="#d42a1e" stroke-width="6" stroke-linecap="round"/><circle cx="${CX}" cy="${CY}" r="10" fill="#121212"/></g>`;
    return s;
}
function drawDial(box, reading) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', `0 0 ${DW} ${DH}`); svg.innerHTML = dialSVG(Number(reading)); box.append(svg);
}
