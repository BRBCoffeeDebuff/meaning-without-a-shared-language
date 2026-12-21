"""Prepare sign incidence and role labels from disjoint State Archives of Assyria editions.

Uses the Akkademia project's archived ORACC files and only Python's standard
library. Run with --manifest to use the frozen sample manifest in place of GitHub
tree enumeration. Raw JSON stays in the local cache.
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


def sample(n):
    """A deterministic sample without replacement of unique P-number records."""
    url = f"https://api.github.com/repos/{REPO}/git/trees/{SHA}?recursive=1"
    with urlopen(url, timeout=90) as response:
        tree = json.load(response)
    if tree['truncated']:
        raise ValueError("Incomplete repository tree")
    rows = [(e['path'], e['sha']) for e in tree['tree']
            if re.fullmatch(r'raw_data/saao/saao\d+/P\d+\.json', e['path'])]
    if len({Path(p).stem for p, _ in rows}) != len(rows) or len(rows) != 5015:
        raise ValueError("Unexpected size or duplicated P identifiers")
    return sorted(rows, key=key)[:n]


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


def prepare(manifest, dest, workers):
    dest.mkdir(exist_ok=True, parents=True)
    raw = dest / 'raw'
    raw.mkdir(exist_ok=True)
    incidence = []
    totals = Counter()
    support = defaultdict(Counter)
    books = defaultdict(set)
    role_counts = Counter()
    audit_roles = defaultdict(Counter)
    ids = set()
    n_documents = Counter()
    seen = set()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for idx, obj in enumerate(pool.map(lambda e: cached(e, raw), manifest)):
            if obj is None:
                continue
            doc = obj['textid']
            if doc in ids:
                raise ValueError('Repeated P identifier')
            ids.add(doc)
            toks = [x for gdl in words(obj['cdl']) for x in signs(gdl)]
            if not toks:
                continue
            # Discard exact duplicate codepoint sequences globally to prevent copies.
            signature = tuple(k for k, _ in toks)
            if signature in seen:
                continue
            seen.add(signature)
            if idx % 2 == 0:
                n_documents['incidence'] += 1
                totals.update(signature)
                # Diagnostic only. These roles never enter the assignment of labels.
                for k, role in toks:
                    if role is not None:
                        audit_roles[k][role] += 1
                incidence.extend((doc, k, v) for k, v in sorted(Counter(signature).items()))
            else:
                n_documents['labels'] += 1
                for k, role in toks:
                    if role is not None:
                        books[k].add(doc)
                        support[k][role] += 1
                        role_counts[role] += 1
    def roles(frac):
        return [(k, int(s[1] > s[0])) for k, s in sorted(support.items())
                if k in totals and sum(s.values()) >= 5 and len(books[k]) >= 2
                and max(s.values()) >= frac * sum(s.values())]
    labels = roles(.90)
    pure = roles(1.0)
    write(dest/'incidence.tsv', ['unit', 'sign', 'count'], incidence)
    write(dest/'gold.tsv', ['sign', 'role'], labels)
    write(dest/'gold_pure.tsv', ['sign', 'role'], pure)
    write(dest/'manifest.tsv', ['path', 'git_blob_sha1'], manifest)
    write(dest/'support.tsv', ['sign', 'n_syllabic', 'n_logographic', 'documents'],
          [(k, s[0], s[1], len(books[k])) for k, s in sorted(support.items())])
    # Estimate how often the separately assigned labels are also the majority
    # on the context documents. Do not change eligibility based on this result.
    def stability(roles):
        pairs = [(k, v) for k, v in roles
                 if sum(audit_roles[k].values()) >= 5
                 and audit_roles[k][0] != audit_roles[k][1]]
        return dict(eligible=len(pairs),
                    agrees=sum(audit_roles[k][v] > audit_roles[k][1-v] for k, v in pairs))
    stats = dict(held_out_majority_audit_90=stability(labels),
                 held_out_majority_audit_pure=stability(pure), candidate_records=len(manifest), nonempty_files=len(ids), used_documents=dict(n_documents),
                 tokens=sum(totals.values()), types=len(totals), incidence_pairs=len(incidence),
                 annotation_tokens=dict(role_counts), n_role_90=dict(Counter(v for _, v in labels)),
                 n_role_pure=dict(Counter(v for _, v in pure)),
                 output_sha256={f: hashlib.sha256((dest/f).read_bytes()).hexdigest()
                                for f in ('incidence.tsv', 'gold.tsv', 'gold_pure.tsv', 'manifest.tsv')})
    (dest/'summary.json').write_text(json.dumps(stats, indent=2)+'\n')
    print(json.dumps(stats, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, default=Path('cuneiform'))
    p.add_argument('--manifest', type=Path)
    p.add_argument('--n', type=int, default=400)
    p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    if a.manifest:
        with a.manifest.open() as f:
            reader = csv.reader(f, delimiter='\t')
            next(reader)
            manifest = [tuple(row) for row in reader]
        if sorted(manifest, key=key) != manifest:
            raise ValueError("Unexpected ordering")
    else:
        manifest = sample(a.n)
    prepare(manifest, a.output, a.workers)
