"""Derive Egyptian sign-type labels from two separately annotated stories.

Mark-Jan Nederhof, St Andrews corpus, PhilologEg 0.5.14 (2020).
https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/align/download.html
https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/unicode/annotation.html

Only two XML resources are read from a verified ZIP/JAR. No Java is run.
Strict roles use exclusively single-sign log or phon assignments across all
observations of the sign pooled across the two texts. Role 1 = logogram,
role 0 = phonogram. A one-occurrence type is allowed in the first table,
and excluded in the 2plus sensitivity check. A looser check uses a minimum
of two same-role occurrences and at least 80 percent of all observations.
The sequence export concatenates all spellings in file order within each
story, indexing positions from zero and leaving ambiguous roles empty.
These labels describe observed function in two literary sources. They cannot
establish exclusive use in the script generally. Other functions and
multi-sign assignments never count as phonograms or logograms.
"""
import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
import re
import urllib.request
from xml.etree import ElementTree as ET
from zipfile import ZipFile

URL = 'https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/align/PhilologEg-0.5.14.jar'
SHA256 = '40c16fca7beee041757e743628f5457da5cb1b7cc067a069339b4be2b7bbcb46'


def read_labels(path, by_story=None, sequence=None):
    if not path.exists():
        with urllib.request.urlopen(URL, timeout=120) as resp:
            data = resp.read()
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError('Unexpected archive digest')
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Unexpected archive digest')
    counts = defaultdict(Counter)
    with ZipFile(path) as archive:
        for title in ['Shipwrecked', 'Westcar']:
            root = ET.fromstring(archive.read(f'corpus/resources/{title}Ortho.xml'))
            audit = Counter()
            pos = 0
            for segment in root.findall('segment'):
                signs = segment.findtext('texthi').strip().split('-')
                assert all(re.fullmatch(r'(?:Aa|[A-Z])\d+[a-z]?', s) for s in signs)
                links = defaultdict(list)
                for ann in segment.findall('./textortho/*'):
                    spans = ann.findall('signs')
                    assert len(spans) == 1
                    start = int(spans[0].get('pos'))
                    length = int(spans[0].get('len', 1))
                    assert 0 <= start < start + length <= len(signs)
                    for loc in range(start, start + length):
                        links[loc].append(ann.tag if length == 1 else 'group')
                for i, sign in enumerate(signs):
                    label = links[i][0] if len(links[i]) == 1 else 'uncertain'
                    if sequence is not None:
                        role = {'phon': '0', 'log': '1'}.get(label, '')
                        sequence.append(f'{title}\t{pos}\t{sign}\t{role}')
                    pos += 1
                    counts[sign][label] += 1
                    audit[label] += 1
                    if by_story is not None:
                        by_story[title, sign][label] += 1
            print(title, len(root.findall('segment')), sum(audit.values()), dict(audit))
    return counts


def export(d, counts, name, minimum, purity):
    lines = ['sign\trole']
    labels = Counter()
    for sign, counts_by_function in sorted(counts.items()):
        for tag, value in [('phon', 0), ('log', 1)]:
            n = counts_by_function[tag]
            if n >= minimum and n >= purity * sum(counts_by_function.values()):
                lines.append(f'{sign}\t{value}')
                labels[tag] += 1
    out = d / name
    out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(out.name, dict(labels), hashlib.sha256(out.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    d = parser.parse_args().directory
    d.mkdir(parents=True, exist_ok=True)
    by_story = defaultdict(Counter)
    sequence = ['unit\tpos\tsign\trole']
    counts = read_labels(d / 'philologeg.jar', by_story, sequence)
    # Document order, never numeric segment IDs. They are not always monotonic.
    (d / 'occegypt.tsv').write_text('\n'.join(sequence) + '\n', encoding='utf-8')
    lines = ['story\tsign\tphon\tlog\tother']
    for (title, sign), c in sorted(by_story.items()):
        other = sum(c.values()) - c['phon'] - c['log']
        lines.append(f"{title}\t{sign}\t{c['phon']}\t{c['log']}\t{other}")
    (d / 'story_counts.tsv').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('Total sign types:', len(counts))
    export(d, counts, 'roles.tsv', 1, 1.0)
    export(d, counts, 'roles_2plus.tsv', 2, 1.0)
    export(d, counts, 'roles_80pct.tsv', 2, 0.8)


if __name__ == '__main__':
    main()
