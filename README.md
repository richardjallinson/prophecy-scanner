# Prophecy Scanner

The Daniel 9:27 Covenant Meter and prophetic news, scanned every morning and evening.
THE FINAL SEVEN YEARS.

**Copyright © 2026 Richard J. Allinson. All rights reserved.** This repository is public only so the website and apps can be served from it; it is not open source. See [LICENSE](LICENSE).

Live site (after GitHub Pages is on): https://richardjallinson.github.io/prophecy-scanner/

## What's here

| File | What it is |
|---|---|
| `index.html` | The app (Meter · News · History · Topics). Reads `data.json`. |
| `data.json` | Readings, headlines, topics, key dates and weekly summaries. Replaced after every scan. |
| `meter.png` | Portrait meter image (1080 wide) for posting. |
| `meter-og.png` | 1200×630 meter image used as the Facebook / link preview. |
| `shim.js`, `d3.min.js` | Small runtime and the d3 charting library (BSD licence, see `d3-LICENSE.txt`). |
| `manifest.webmanifest`, `icon-*.png`, `apple-touch-icon.png` | Lets phones install it as an app. |
| `tools/` | Scripts that rebuild `data.json` and the images. |

## One-time setup

1. Create a **public** repository named `prophecy-scanner` on github.com.
2. Upload every file and folder in this package to it (Add file → Upload files).
3. Settings → Pages → Source: **Deploy from a branch**, Branch: **main**, folder **/ (root)** → Save.
4. Wait a minute, then open https://richardjallinson.github.io/prophecy-scanner/

## Publish step (for the scheduled scans)

The scans keep their data in the private Prophecy Scanner page on claude.ai
(https://claude.ai/artifact/Cf8rzZbg3RphLs6SjQEvZN). After each scan, to publish:

1. With ArtifactData `list` and `out_dir` = `EXPORT`, save these collections:
   `data/meter/readings`, `data/meter/headlines`, `data/scanner/topics`, `data/scanner/dates`, `data/scanner/weekly`.
2. In a clone of this repository:
   ```
   pip install pillow   # once per machine; makes the pictures about 80% smaller
   python3 tools/export.py EXPORT > data.json
   node tools/render.js
   git add data.json meter.png meter-og.png
   git commit -m "Scan update"
   git push
   ```
Watch words and topic keywords are never published.
