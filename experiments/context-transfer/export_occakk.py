"""Pool complete observed sequences from both panels for occurrence-level transfer.

Run after cuneiform.py. Each row has a zero-based position in the filtered
sequence, preserving the source GDL order across successive lines and words.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from cuneiform import cached, key, signs, words, write


def export(root):
    with (root / 'manifest.tsv').open(encoding='utf8') as f:
        reader = csv.reader(f, delimiter='\t')
        next(reader)
        manifest = [tuple(r) for r in reader]
    if sorted(manifest, key=key) != manifest:
        raise ValueError('Unexpected ordering')
    seen, ids, rows = set(), set(), []
    tally = Counter()
    by_sign = defaultdict(Counter)
    for entry in manifest:
        obj = cached(entry, root / 'raw')
        if obj is None:
            continue
        doc = obj['textid']
        if doc in ids:
            raise ValueError('Repeated P identifier')
        ids.add(doc)
        toks = [token for gdl in words(obj['cdl']) for token in signs(gdl)]
        signature = tuple(k for k, _ in toks)
        if not signature or signature in seen:
            continue
        seen.add(signature)
        for pos, (k, role) in enumerate(toks):
            rows.append((doc, pos, k, role))
            tally['unlabeled' if role is None else str(role)] += 1
            by_sign[k][role] += 1
    path = root / 'occakk.tsv'
    write(path, ['unit', 'pos', 'sign', 'role'], rows)
    stats = dict(documents=len(seen), tokens=len(rows), types=len(by_sign),
                 counts=dict(tally), labeled_tokens=tally['0'] + tally['1'],
                 mixed_types=sum(1 for r in by_sign.values() if r[0] and r[1]),
                 mixed_labeled_tokens=sum(r[0] + r[1] for r in by_sign.values() if r[0] and r[1]),
                 output_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (root/'occakk_summary.json').write_text(json.dumps(stats, indent=2)+'\n')
    print(json.dumps(stats, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', type=Path, default=Path('cuneiform'))
    export(p.parse_args().input)
