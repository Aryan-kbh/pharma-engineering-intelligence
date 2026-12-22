"""Bundle the accepted CSV detail and local assets into one offline page."""
from pathlib import Path
import csv
import json

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'data' / 'exports'
SOURCE = HERE / 'src'
TABLES = ('snapshot lines equipment products batches defects defect_categories '
          'projects dependencies milestones owners actions deviations').split()


def bundle():
    data = {}
    for table in TABLES:
        with (DATA / (table + '.csv')).open(encoding='utf-8-sig', newline='') as f:
            data[table] = list(csv.reader(f))
    html = (SOURCE / 'shell.html').read_text(encoding='utf-8')
    for section in ['theme.css', 'metrics.js', 'report.js']:
        html = html.replace('<!--' + section + '-->', (SOURCE / section).read_text(encoding='utf-8'))
    return html.replace('<!--DATA-->', json.dumps(data, separators=(',', ':')).replace('<', r'\u003c'))


if __name__ == '__main__':
    (HERE / 'Engineering_Explorer.html').write_text(bundle(), encoding='utf-8')
