"""Build Egyptian sign-by-spell counts from the UD-EPC Pyramid Texts.

Source: Roberto A. Díaz Hernández, Old Egyptian annotations, in Roberto A.
Díaz Hernández, Bruno Guillaume and Daniel Zeman (eds), The UD-EPC
Treebank, v2.19, November 2026. CC BY-SA 4.0.
https://github.com/UniversalDependencies/UD_Egyptian-PC
Only the orthographic 'Hiero' field is read for features. Sentence titles,
king, edition and spell identify context groups. No readings or grammatical
classes are included. Remove bracketed/restored sign spellings, skip missing
glyphs, collapse word boundaries, and retain the original Unicode block
U+13000..U+1342F. Choose the longest retained witness for each spell to
reduce repetition of versions across pyramids. The result consists of
editorial spell contexts, not independent physical artifacts. A second
file uses only Unas as a single-monument stress test. Overlap with TLA is
possible. Keep both Egyptian sources in one script family.
"""
import argparse
import hashlib
import re
import unicodedata as ud
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REF = '1d3ac884bb91fbd227858e701b4225d5c62c534d'
URL = f'https://raw.githubusercontent.com/UniversalDependencies/UD_Egyptian-PC/{REF}'
HASHES = {
    'dev': '89002e53321caa9080b264efeb82768b6a4d1537af5ea95876b9f588b3a001bc',
    'test': 'a92d01392bf4aa92a4da087d116f94aaf78202232d8a1fbe931cad6372b1fbe4',
    'train': '2dca04a4e8dec35b56b37af9c4d33ce7fa0491d1378a8f6549b5d1943cc49806',
}


def fetch(directory, part):
    name = f'egy_pc-ud-{part}.conllu'
    p = directory / name
    if not p.exists():
        with urllib.request.urlopen(f'{URL}/{name}', timeout=120) as resp:
            p.write_bytes(resp.read())
    b = p.read_bytes()
    if hashlib.sha256(b).hexdigest() != HASHES[part]:
        raise ValueError('Unexpected source digest ' + name)
    return b.decode('utf-8')


def gardiner(glyph):
    name = ud.name(glyph, '').split(' ')[-1]
    m = re.fullmatch(r'([A-Z]+)([0-9]+)([A-Z]*)', name)
    if not m:
        return None
    return ('Aa' if m[1] == 'AA' else m[1]) + str(int(m[2])) + m[3].lower()


def parse_spelling(block):
    # Prefer the multiword token's orthographic surface form, when present.
    # If absent, retain constituent spellings rather than losing those glyphs.
    skip_until = 0
    signs = []
    for row in block.splitlines():
        fields = row.split('\t')
        if len(fields) != 10 or '.' in fields[0]:
            continue
        token_ids = list(map(int, fields[0].split('-')))
        if token_ids[0] <= skip_until:
            continue
        misc = dict(part.split('=', 1) for part in fields[-1].split('|') if '=' in part)
        h = misc.get('Hiero', '')
        if not h or h in ('No', 'Lost'):
            continue
        if len(token_ids) == 2:
            skip_until = token_ids[1]
        if '[' in h or ']' in h or '_Rest' in misc.get('ID', ''):
            continue
        for glyph in h:
            if 0x13000 <= ord(glyph) <= 0x1342f:
                code = gardiner(glyph)
                if code:
                    signs.append(code)
    return signs


def assemble(directory):
    witnesses = defaultdict(Counter)
    n = 0
    for part in HASHES:
        text = fetch(directory, part)
        for block in text.strip().split('\n\n'):
            meta = dict(re.findall(r'^# (\w+) = (.+)$', block, re.M))
            if meta.get('title') != 'PT':
                continue
            n += 1
            key = (meta['spell'], meta['king'], meta['edition'])
            witnesses[key].update(parse_spelling(block))
    print(f'{n} Pyramid Text sentences, {len(witnesses)} spell/king/edition groups')
    return witnesses


def emit(directory, filename, witnesses, king=None):
    choices = defaultdict(list)
    for (spell, k, edition), counts in witnesses.items():
        if counts and (king is None or king == k):
            choices[spell].append((sum(counts.values()), k, edition, counts))
    distinct = set()
    counts = Counter()
    selected = Counter()
    rows = ['unit\tsign\tcount']
    for spell, alternatives in sorted(choices.items()):
        _, k, edition, witness = max(alternatives, key=lambda a: a[:3])
        # Duplicate bags add no information to binary incidence.
        sig = tuple(sorted(witness.items()))
        if sig in distinct:
            continue
        distinct.add(sig)
        selected[k] += 1
        counts.update(witness)
        for sign, freq in sig:
            rows.append(f'PT_{spell}\t{sign}\t{freq}')
    out = directory / filename
    out.write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print(filename, len(distinct), 'units', len(counts), 'signs', sum(counts.values()),
          'tokens', len(rows) - 1, 'edges', dict(selected), hashlib.sha256(out.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    d = parser.parse_args().directory
    d.mkdir(parents=True, exist_ok=True)
    w = assemble(d)
    emit(d, 'egypt.tsv', w)
    emit(d, 'unas.tsv', w, king='Unas')


if __name__ == '__main__':
    main()
