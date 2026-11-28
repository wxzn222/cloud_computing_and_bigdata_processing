import csv
import json
from pathlib import Path


root = Path.cwd()
rows = [
    json.loads(line)
    for line in (root / 'data/raw/documents.jsonl').read_text(encoding='utf-8').splitlines()
]
latest = {}
for row in rows:
    previous = latest.get(row['doc_id'])
    if previous is None or row['version'] > previous['version']:
        latest[row['doc_id']] = row
active_keys = {
    (row['doc_id'], row['version'])
    for row in latest.values()
    if row.get('status', 'approved') == 'approved'
}
output = root / 'submissions/lab05/04_数据与清单/文档版本与有效清单.csv'
with output.open('w', encoding='utf-8-sig', newline='') as stream:
    writer = csv.writer(stream)
    writer.writerow([
        'doc_id', 'title', 'version', 'visibility', 'status', 'chars', 'included', 'reason'
    ])
    for row in rows:
        key = (row['doc_id'], row['version'])
        if key in active_keys:
            included = 'yes'
            reason = 'latest approved version'
        elif row['status'] != 'approved':
            included = 'no'
            reason = row['status']
        elif latest[row['doc_id']]['version'] != row['version']:
            included = 'no'
            reason = 'superseded by newer version'
        else:
            included = 'no'
            reason = 'not selected'
        writer.writerow([
            row['doc_id'], row['title'], row['version'], row['visibility'], row['status'],
            len(row['text']), included, reason,
        ])
print(output.resolve())
