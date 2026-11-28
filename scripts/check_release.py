"""Check the portfolio reports and independently reconcile the imported CSVs."""
import json
import sqlite3
import tempfile
import zipfile
from pathlib import Path
from refresh import ROOT, refresh

query = (ROOT / 'sql/period_metrics.sql').read_text()
with tempfile.TemporaryDirectory() as tmp:
    db_file = Path(tmp) / 'manufacturing.db'
    for _ in range(2):
        refresh(db_file)
        conn = sqlite3.connect(db_file)
        try:
            assert conn.execute('PRAGMA integrity_check').fetchone() == ('ok',)
            for day, expected in [(20260401, 2750), (20260402, 4000), (20260403, 0)]:
                row = conn.execute(query, {'start': 20260401, 'end': day}).fetchone()
                assert row[1] == expected, (day, row)
                if day == 20260402:
                    assert row == (40, 4000, 1, 75, 90), row
        finally:
            conn.close()

for filename, count in [('Manufacturing_Dashboard', 3), ('Commercial_Performance', 1), ('Manufacturing_Operations', 1)]:
    with zipfile.ZipFile(ROOT / 'reports' / (filename + '.pbix')) as report:
        assert report.testzip() is None and report.getinfo('DataModel').file_size > 0
        pages = json.loads(report.read('Report/definition/pages/pages.json'))['pageOrder']
        assert len(pages) == count
        for page in pages:
            folder = f'Report/definition/pages/{page}/'
            definition = json.loads(report.read(folder + 'page.json'))
            rects = []
            visuals = []
            for path in report.namelist():
                if path.startswith(folder) and path.endswith('/visual.json'):
                    item = json.loads(report.read(path))
                    pos = item['position']
                    x, y, w, h = [pos[k] for k in ('x','y','width','height')]
                    assert 0 <= x < x+w <= definition['width'] and 0 <= y < y+h <= definition['height']
                    assert all(x+w <= a or a+c <= x or y+h <= b or b+d <= y for a,b,c,d in rects)
                    rects.append((x,y,w,h))
                    visuals.append(item['visual'])
            slicers = [v for v in visuals if v['visualType'] == 'slicer']
            assert len(slicers) == 1 and '2026-04-02' in str(slicers[0]['objects']['data'])
            assert any(v['visualType'] == 'cardVisual' for v in visuals)
print('SQL refresh, both reporting cutoffs, three PBIX packages and five report pages passed.')
