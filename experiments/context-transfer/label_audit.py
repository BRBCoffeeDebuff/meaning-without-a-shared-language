"""Check the pilot's Egyptian sign-function labels against PhilologEg.

Run python label_audit.py WORKSPACE to print the aggregate audit. It needs
the outputs of egypt_roles.py, egypt_ud.py, and the pilot's Unikemet file.
Roles 0 and 1 correspond to phonogram and logogram. Occurrence agreement
against a catalogue measures what one fixed label per sign can capture.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from egypt_ud import gardiner


def read_tsv(p):
    with p.open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def catalog(root):
    labels = {}
    with (root/'raw_maya'/'egyptian-functions.tsv').open(encoding='utf-8') as f:
        for line in f:
            code, key, value = line.rstrip('\n').split('\t')
            cp = int(code[2:], 16)
            if key != 'kEH_Func' or not 0x13000 <= cp <= 0x1342f:
                continue
            sign = gardiner(chr(cp))
            if re.fullmatch(r'logogram\s*\([^()]+\)', value.lower()):
                labels[sign] = 1
            elif re.fullmatch(r'phonemogram(?:\s*\([^()]+\))?', value.lower()):
                labels[sign] = 0
    return labels


def audit(root):
    d = root/'inputs_egypt'
    rows = read_tsv(d/'story_counts.tsv')
    u = catalog(root)
    result = {'catalog_types': len(u)}
    for fname in ['roles', 'roles_2plus', 'roles_80pct']:
        roles = {r['sign']: int(r['role']) for r in read_tsv(d/(fname+'.tsv'))}
        overlap = set(roles) & set(u)
        cm = [[sum(roles[s] == i and u[s] == j for s in overlap) for j in (0,1)] for i in (0,1)]
        result[fname] = {
            'types': len(roles), 'catalog_overlap': len(overlap),
            'rows_story_columns_catalog': cm,
            'agreement': sum(roles[s] == u[s] for s in overlap) / len(overlap)}
    for title in ['Shipwrecked','Westcar','pooled']:
        obs = defaultdict(Counter)
        for r in rows:
            if title != 'pooled' and r['story'] != title:
                continue
            for i, field in enumerate(['phon','log','other']):
                obs[r['sign']][i] += int(r[field])
        eligible = {s for s,c in obs.items() if c[0] + c[1]}
        mixed = {s for s in eligible if obs[s][0] and obs[s][1]}
        cm = [[sum(obs[s][i] for s in eligible & set(u) if u[s] == j)
               for j in (0,1)] for i in (0,1)]
        result[title] = {
            'types': len(obs), 'positions': sum(sum(c.values()) for c in obs.values()),
            'eligible_types': len(eligible), 'eligible_occurrences': sum(obs[s][0]+obs[s][1] for s in eligible),
            'mixed_types': len(mixed), 'mixed_occurrences': sum(obs[s][0]+obs[s][1] for s in mixed),
            'eligible_types_in_catalog': len(eligible & set(u)),
            'occurrence_rows_story_columns_catalog': cm,
            'catalog_balanced_accuracy': sum(cm[i][i]/sum(cm[i]) for i in (0,1))/2}
    return result


if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])), indent=2))
