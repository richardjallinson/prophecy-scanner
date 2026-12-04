#!/usr/bin/env python3
"""Build data.json from a folder of Prophecy Scanner documents.
usage: python3 tools/export.py EXPORT_DIR > data.json
EXPORT_DIR holds data/meter/readings/*.json, data/meter/headlines/*.json,
data/scanner/{topics,dates,weekly}/*.json (one document per file, file name = id)."""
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
headlines = sorted(load('data/meter/headlines'), key=lambda r: str(r.get('at', '')))[-400:]
topics = [t for t in load('data/scanner/topics') if t.get('on') is not False]
for t in topics: t.pop('keywords', None)
data = {
    'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
    'readings': readings, 'headlines': headlines, 'topics': topics,
    'dates': load('data/scanner/dates'), 'weekly': load('data/scanner/weekly'),
}
json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
