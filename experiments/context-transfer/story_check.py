"""Check source-trained scores against all eligible direct log/phon uses.

For each Egyptian sign, assign the same score to every occurrence. Estimate
precision with counts from independently annotated narratives, weighting by
the number of uses of each role. This cannot disambiguate uses of one sign.
Pyramid Texts provide the only feature matrix. Both stories are held out
and their texts do not contribute to that matrix. Report conditional 95%
bootstrap intervals for macro-AP gain, resampling all uses of a sign family
together. Only two narratives are available, so these intervals cannot
measure generalization to other genres or documents.
"""
from collections import defaultdict
import csv
import json
from pathlib import Path
import re
import sys
import numpy as np
from analysis import Study, fit, SEED
from sklearn.metrics import average_precision_score


def weighted_score(counts, scores):
    # count columns 0,1 give the number of sound,word uses of each sign.
    out = []
    for cl in [0,1]:
        s = scores if cl == 1 else -scores
        order = np.argsort(-s)
        end = np.r_[np.flatnonzero(np.diff(s[order])), len(s)-1]
        pos = counts[order, cl].cumsum()[end]
        total = counts[order].sum(1).cumsum()[end]
        out.append(float(np.diff(np.r_[0,pos]) @ (pos / total) / pos[-1]))
    return np.array(out)


def summarize(groups, counts, predictions):
    weights = counts.ravel()
    labels = np.tile([0,1], len(counts))
    scores = {}
    for name, s in predictions.items():
        aps = weighted_score(counts, s)
        check = [average_precision_score(labels == j, np.repeat(s*(2*j-1),2),
                                         sample_weight=weights) for j in [0,1]]
        assert np.allclose(aps, check)
        scores[name] = dict(phon_ap=aps[0], log_ap=aps[1], macro_ap=aps.mean())
    res = dict(covered_uses=counts.sum(0).tolist(), covered_types=len(counts),
               covered_groups=len(set(groups)), scores=scores)
    rng = np.random.default_rng(SEED)
    indices = [np.flatnonzero(groups == k) for k in np.unique(groups)]
    diff = []
    for _ in range(2000):
        ix = np.concatenate([indices[j] for j in rng.integers(len(indices), size=len(indices))])
        if min(counts[ix].sum(0)) == 0:
            continue
        pair = [weighted_score(counts[ix], predictions[k][ix]).mean()
                for k in ('context', 'frequency')]
        diff.append(pair[0] - pair[1])
    res['ci_context_minus_frequency'] = np.quantile(diff, [.025,.975]).tolist()
    return res


def run(root):
    study = Study(root)
    ids, _, _, features, _ = study.graphs['Pyramid']
    ids = np.array(ids)
    rows = list(csv.DictReader((root/'inputs_egypt'/'story_counts.tsv').open(), delimiter='\t'))
    out = {}
    for source in ['Maya', 'LinearB']:
        x,y = study.view(source)[:2]
        base = {}
        for k, lim in [('frequency',1),('size',3),('context',8)]:
            base[k] = fit([(x[:,:lim], y)])(features[:,:lim])
        results = {}
        for title in ['pooled','Shipwrecked','Westcar']:
            obs = defaultdict(lambda: np.zeros(2,dtype=int))
            for r in rows:
                if title != 'pooled' and r['story'] != title:
                    continue
                obs[r['sign']] += [int(r['phon']),int(r['log'])]
            count = np.array([obs[s] for s in ids])
            keep = count.sum(1)>0
            g = np.array([re.sub(r'[a-z]+$', '', s) for s in ids[keep]])
            result = summarize(g, count[keep], {k:v[keep] for k,v in base.items()})
            result['available_uses'] = np.vstack(list(obs.values())).sum(0).tolist()
            results[title] = result
            print(source, title, result['covered_uses'], result['available_uses'],
                  {k:round(v['macro_ap'],3) for k,v in result['scores'].items()},
                  result['ci_context_minus_frequency'], flush=True)
        out[source] = results
    return out


if __name__ == '__main__':
    results = run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(results, indent=2)+'\n')
