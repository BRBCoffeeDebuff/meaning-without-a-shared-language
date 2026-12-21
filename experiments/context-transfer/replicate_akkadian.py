"""Prepare untouched 400-record ORACC panels using the original cuneiform.py parser.

Usage with cuneiform.py in the same directory:
    python replicate_akkadian.py --first cuneiform --output replication
    python replicate_akkadian.py --first cuneiform --previous replication --output replication2

The first directory holds the original sample. Each previous directory holds
the next 400 records in the pre-existing hash order. Supply --manifest to
reuse an archived panel manifest without querying the GitHub tree.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from cuneiform import cached, key, sample, signs, words, write


def read_manifest(path):
    with path.open(encoding='utf8', newline='') as f:
        rows = csv.reader(f, delimiter='\t')
        if next(rows) != ['path', 'git_blob_sha1']:
            raise ValueError(f"Unexpected manifest fields in {path}")
        items = [tuple(row) for row in rows]
    if len(items) != 400:
        raise ValueError(f"Expected exactly 400 candidate paths in {path}")
    return items


def previous_signatures(roots):
    seen = {}
    for root in roots:
        streams = defaultdict(list)
        with (root / 'occakk.tsv').open(encoding='utf8', newline='') as f:
            for row in csv.DictReader(f, delimiter='\t'):
                stream = streams[row['unit']]
                if len(stream) != int(row['pos']):
                    raise ValueError(f"Broken order in {root}")
                stream.append(row['sign'])
        for doc, seq in streams.items():
            if tuple(seq) in seen:
                raise ValueError(f"Duplicate stream in prior panels for {doc}")
            seen[tuple(seq)] = doc
    return seen


def prepare(roots, dest, workers, new_manifest):
    start = 400 * len(roots)
    dest.mkdir(exist_ok=True, parents=True)
    raw = dest / 'raw'
    raw.mkdir(exist_ok=True)
    prior = [row for root in roots for row in read_manifest(root / 'manifest.tsv')]
    if new_manifest:
        chunk = read_manifest(new_manifest)
    else:
        base = sample(start + 400)
        if base[:start] != prior:
            raise ValueError("Prior manifests do not match the beginning of the sample")
        chunk = base[start:]
    all_entries = prior + chunk
    if sorted(all_entries, key=key) != all_entries:
        raise ValueError("Unexpected SHA-256 order")
    if len({Path(path).stem for path, _ in all_entries}) != start + 400:
        raise ValueError("Repeated text IDs or incomplete panel")
    seen = previous_signatures(roots)
    origin = set(seen)
    excluded, rows = [], []
    tally, by_sign = Counter(), defaultdict(Counter)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for idx, obj in enumerate(pool.map(lambda e: cached(e, raw), chunk), start):
            doc = Path(chunk[idx-start][0]).stem
            if obj is None:
                excluded.append((idx, doc, 'empty_blob', ''))
                continue
            toks = [x for gdl in words(obj['cdl']) for x in signs(gdl)]
            stream = tuple(k for k, _ in toks)
            if not stream:
                excluded.append((idx, doc, 'no_retained_signs', ''))
                continue
            if stream in seen:
                reason = 'duplicate_earlier_panel' if stream in origin else 'duplicate_this_panel'
                excluded.append((idx, doc, reason, seen[stream]))
                continue
            seen[stream] = doc
            for pos, (k, role) in enumerate(toks):
                rows.append((doc, pos, k, role))
                tally['unlabeled' if role is None else str(role)] += 1
                by_sign[k][role] += 1
    write(dest/'manifest.tsv', ['path', 'git_blob_sha1'], chunk)
    write(dest/'occakk.tsv', ['unit', 'pos', 'sign', 'role'], rows)
    write(dest/'excluded.tsv', ['sorted_position', 'unit', 'reason', 'matching_unit'], excluded)
    stats = dict(first_index=start, last_index=start+399, candidate_records=len(chunk),
                 previous_distinct_streams=len(origin), exclusions=dict(Counter(e[2] for e in excluded)),
                 documents=len(seen)-len(origin), tokens=len(rows), types=len(by_sign),
                 counts=dict(tally), labeled_tokens=tally['0'] + tally['1'],
                 mixed_types=sum(1 for c in by_sign.values() if c[0] and c[1]),
                 mixed_labeled_tokens=sum(c[0] + c[1] for c in by_sign.values() if c[0] and c[1]),
                 output_sha256={name: hashlib.sha256((dest / name).read_bytes()).hexdigest()
                                for name in ('occakk.tsv', 'manifest.tsv', 'excluded.tsv')})
    if stats['documents'] + len(excluded) != len(chunk):
        raise ValueError('Record accounting failed')
    (dest/'occakk_summary.json').write_text(json.dumps(stats, indent=2)+'\n')
    print(json.dumps(stats, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--first', type=Path, required=True)
    p.add_argument('--previous', type=Path, nargs='*', default=[])
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--manifest', type=Path)
    p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    prepare([a.first] + a.previous, a.output, a.workers, a.manifest)
