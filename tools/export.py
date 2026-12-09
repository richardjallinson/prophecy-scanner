#!/usr/bin/env python3
"""Build data.json from a folder of Prophecy Scanner documents.
usage: python3 tools/export.py EXPORT_DIR > data.json
EXPORT_DIR holds data/meter/readings/*.json, data/meter/headlines/*.json,
data/scanner/{topics,dates,weekly}/*.json (one document per file, file name = id).
Headlines with kind == "sign" (disasters and unrest) go to data.signs, not data.headlines."""
import json, sys, os, glob, datetime
root = sys.argv[1]
def load(rel):
    out = []
    for p in sorted(glob.glob(os.path.join(root, rel, '*.json'))):
        try:
            d = json.load(open(p))
        except Exception:
            continue
        d['id'] = os.path.splitext(os.path.basename(p))[0]
        out.append(d)
    return out
readings = sorted(load('data/meter/readings'), key=lambda r: str(r.get('at', '')))
allh = sorted(load('data/meter/headlines'), key=lambda r: str(r.get('at', '')))
signs = [h for h in allh if h.get('kind') == 'sign'][-300:]
headlines = [h for h in allh if h.get('kind') != 'sign'][-400:]
topics = [t for t in load('data/scanner/topics') if t.get('on') is not False]
for t in topics: t.pop('keywords', None)
dates = load('data/scanner/dates')
# Fixed key dates kept in the repository (tools/extra-dates.json), added unless the page already has that id.
try:
    have = {d.get('id') for d in dates}
    for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extra-dates.json'))):
        if x.get('id') not in have: dates.append(x)
except Exception:
    pass
data = {
    'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
    'readings': readings, 'headlines': headlines, 'signs': signs, 'topics': topics,
    'dates': dates, 'weekly': load('data/scanner/weekly'),
}
json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
