"""Acquire a hash-ordered RINAP panel, excluding exact repeats in previous panels.

This script is standalone. It uses the original cuneiform.py parser functions
verbatim, plus an independent sample frame of composite royal inscriptions.
"""
import argparse
import csv
import hashlib
import json
import re
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

REPO = "gaigutherz/Akkademia"
SHA = "4684b30d95cfc02c22ec2b4d006ba65d2bbd6996"


def key(row):
    return hashlib.sha256(('AKK2026' + Path(row[0]).stem).encode()).hexdigest()


def cached(entry, raw):
    path, sha = entry
    if sha == 'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391':
        return None  # Empty Git blob. Keep its original position in the split.
    local = raw / Path(path).name
    url = f"https://raw.githubusercontent.com/{REPO}/{SHA}/{path}"
    if not local.exists():
        for attempt in range(3):
            try:
                with urlopen(url, timeout=45) as response:
                    b = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    else:
        b = local.read_bytes()
    if hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest() != sha:
        raise ValueError(f"File mismatch for {path}")
    obj = json.loads(b)
    if 'CC0' not in obj['license'] or obj['textid'] != local.stem:
        raise ValueError(f"Check license or P identifier for {path}")
    if not local.exists():
        local.write_bytes(b)
    return obj


def words(cdl):
    for n in cdl:
        if n.get('node') == 'l':
            f = n.get('f', {})
            if f.get('lang', '').split('-')[0] == 'akk':
                yield f.get('gdl', [])
        yield from words(n.get('cdl', []))


def signs(nodes, det=False):
    for n in nodes:
        # Discard damaged, missing, queried, and editorial gloss material.
        if 'break' in n or 'queried' in n or 'gloss' in n:
            continue
        if 'group' in n:
            yield from signs(n['group'], det)
        elif 'det' in n:
            yield from signs(n.get('seq', []), True)
        elif 'utf8' in n:
            # Incidence includes visible constituents of compounds and determinatives.
            # These two cases never supply role labels.
            glyphs = n['utf8']
            role = None
            if len(glyphs) == 1 and not det:
                if n.get('role') == 'logo':
                    role = 1
                elif 'v' in n and 'role' not in n and n['v'].islower() and n['v'] != 'x':
                    role = 0
            for glyph in glyphs:
                if 0x12000 <= ord(glyph) <= 0x123FF:
                    yield f'U+{ord(glyph):05X}', role


def write(path, header, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        out = csv.writer(f, delimiter='\t', lineterminator='\n')
        out.writerow(header)
        out.writerows(rows)


def frame(manifest, start=0, count=400):
    if not (0 <= start < start + count <= 827):
        raise ValueError("Invalid sample range")
    if manifest:
        with manifest.open(encoding='utf8') as f:
            reader = csv.DictReader(f, delimiter='\t')
            rows = [(r['path'], r['git_blob_sha1']) for r in reader]
    else:
        url = f"https://api.github.com/repos/{REPO}/git/trees/{SHA}?recursive=1"
        with urlopen(url, timeout=90) as response:
            tree = json.load(response)
        if tree['truncated']:
            raise ValueError('Truncated repository tree')
        entries = [(e['path'], e['sha']) for e in tree['tree']
                   if re.fullmatch(r'raw_data/rinap/rinap[1-5]/Q\d+\.json', e['path'])]
        if len(entries) != 827 or len({Path(e[0]).stem for e in entries}) != 827:
            raise ValueError('Unexpected RINAP frame')
        rows = sorted(entries, key=key)[start:start + count]
    if len(rows) != count or rows != sorted(rows, key=key):
        raise ValueError('Unexpected sample size or order')
    if any(not re.fullmatch(r'raw_data/rinap/rinap[1-5]/Q\d+\.json', e[0]) for e in rows):
        raise ValueError('Invalid RINAP path')
    return rows


def read_previous(roots):
    prior_ids, seen, checksums = set(), {}, []
    for root in roots:
        p = root/'occakk.tsv'
        checksums.append(hashlib.sha256(p.read_bytes()).hexdigest())
        streams = defaultdict(list)
        with p.open(encoding='utf8') as f:
            for row in csv.DictReader(f, delimiter='\t'):
                seq = streams[row['unit']]
                if len(seq) != int(row['pos']):
                    raise ValueError('Nonconsecutive sign positions')
                seq.append(row['sign'])
        for doc, stream in streams.items():
            if doc in prior_ids or tuple(stream) in seen:
                raise ValueError(f'Duplicate across prior panels at {doc}')
            prior_ids.add(doc)
            seen[tuple(stream)] = doc
    if sum(k.startswith('P') for k in prior_ids) != 1192:
        raise ValueError('Expected 1,192 prior SAA texts')
    return prior_ids, seen, checksums


def prepare(manifest, roots, out, workers, start=0):
    if len(roots) != (4 if start else 3):
        raise ValueError('Supply three SAA panels and, for the extension, the first royal panel')
    if out.resolve() in {p.resolve() for p in roots}:
        raise ValueError('Output must differ from all previous panels')
    if start:
        combined = frame(roots[3]/'manifest.tsv', 0, start) + manifest
        if combined != sorted(combined, key=key) or len({Path(p).stem for p, _ in combined}) != len(combined):
            raise ValueError('Invalid combined RINAP sample order or repeated Q-number')
    out.mkdir(parents=True, exist_ok=True)
    raw = out/'raw'
    raw.mkdir(exist_ok=True)
    ids, seen, checksums = read_previous(roots)
    prior = set(seen)
    if start == 400 and len(prior) != 1561:
        raise ValueError('Expected 1,561 distinct SAA and first-panel RINAP texts')
    rows, excluded = [], []
    roles, by_sign = Counter(), defaultdict(Counter)
    n_volume, lengths = Counter(), []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i, obj in enumerate(pool.map(lambda e: cached(e, raw), manifest)):
            entry = Path(manifest[i][0])
            i += start
            unit = entry.stem
            if unit in ids:
                raise ValueError('Repeated document identifier')
            ids.add(unit)
            if obj is None:
                excluded.append((i, unit, 'empty_blob', ''))
                continue
            toks = [x for gdl in words(obj['cdl']) for x in signs(gdl)]
            keyseq = tuple(k for k, _ in toks)
            if not keyseq:
                excluded.append((i, unit, 'no_retained_signs', ''))
                continue
            if keyseq in seen:
                if keyseq not in prior:
                    reason = 'duplicate_rinap'
                elif seen[keyseq].startswith('P'):
                    reason = 'duplicate_saa'
                else:
                    reason = 'duplicate_prior_rinap'
                excluded.append((i, unit, reason, seen[keyseq]))
                continue
            seen[keyseq] = unit
            n_volume[entry.parent.name] += 1
            lengths.append((len(toks), unit))
            for pos, (k, role) in enumerate(toks):
                rows.append((unit, pos, k, role))
                roles['unlabeled' if role is None else str(role)] += 1
                by_sign[k][role] += 1
    if len(lengths) + len(excluded) != len(manifest):
        raise ValueError('Incorrect sample accounting')
    write(out/'manifest.tsv', ['path','git_blob_sha1'], manifest)
    write(out/'occakk.tsv', ['unit','pos','sign','role'], rows)
    write(out/'excluded.tsv', ['sorted_position','unit','reason','matching_unit'], excluded)
    stats = dict(candidate_records=len(manifest), prior_unique_streams=len(prior),
                 prior_occakk_sha256=checksums, documents=len(lengths), tokens=len(rows),
                 types=len(by_sign), counts=dict(roles), labeled_tokens=roles['0']+roles['1'],
                 mixed_types=sum(1 for c in by_sign.values() if c[0] and c[1]),
                 mixed_labeled_tokens=sum(c[0]+c[1] for c in by_sign.values() if c[0] and c[1]),
                 used_texts_by_volume=dict(n_volume),
                 exclusions=dict(Counter(r[2] for r in excluded)),
                 largest_ten_tokens=sum(n for n, _ in sorted(lengths,reverse=True)[:10]),
                 longest_text_tokens=max(lengths)[0],
                 output_sha256={name:hashlib.sha256((out/name).read_bytes()).hexdigest()
                                for name in ('manifest.tsv','occakk.tsv','excluded.tsv')})
    (out/'occakk_summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--saa', '--prior', nargs='+', type=Path, required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--count', type=int, default=400)
    p.add_argument('--output', type=Path)
    p.add_argument('--manifest', type=Path)
    p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    out = a.output or Path('royal2' if a.start else 'royal')
    prepare(frame(a.manifest, a.start, a.count), a.saa, out, a.workers, a.start)
