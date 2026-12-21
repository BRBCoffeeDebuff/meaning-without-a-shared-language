# What can the neighbors of a sign tell us?

**20 December 2026 · Research note v0.2 · Exploratory, without independent peer review**

Imagine that the same mark occurs twice on a clay tablet. In one place it stands for a whole word. In the other it spells a sound. A picture of the mark, or a count of how often it appears, gives the same answer for both. Can the marks on either side help us tell the two uses apart?

**Yes, to a modest extent within Akkadian cuneiform.** A rule trained on one archive ranked the word use higher in 58.7% of comparisons on a separate set of royal inscriptions, after averaging within signs. A method that always ties gets 50%. Training omitted the labeled uses of each sign being evaluated. The experiment supplies a way to prioritize ambiguous occurrences for review. It cannot tell us which word to read.

**Across unrelated writing traditions, the broader hypothesis failed this test.** In both the Maya and Linear B comparisons, just counting the records that contain each sign did better than the Egyptian-trained model with information about which signs appear together. The two experiments ask different questions and use different scores.

## 1. Moving between writing traditions

Each sign received a score from unlabeled membership in records. We excluded readings, shapes, names, translations, IDs and topic labels from this model. Each corpus supplied its own percentile ranks. Scoring uses a full unlabeled target collection, so results describe a corpus analysis rather than predictions on an isolated new object. The [original plan](design.md) fixed the Egyptian source and both primary targets before scoring. The earlier Maya pilot had already used this catalogue.

| Source or target | Unit | Records | Observed signs | Scored sound / word signs |
|---|---|---:|---:|---:|
| Earlier Egyptian | Distinct filtered sequence | 9,849 | 729 | 225 / 218 |
| Classic Maya | Linked artifact | 629 | 727 | 150 / 303 |
| Linear B | Tablet identifier | 4,451 | 200 | 67 / 113 |
| Akkadian, additional comparison | Text for features, separate 197 for labels | 200 | 289 | 75 / 43 |

The target metric is macro-average precision. It measures how well the model ranks each class, giving both equal weight. A constant score gives .500. These figures do not report the fraction of signs translated correctly. The intervals resample target sign groups with fixed source and predictions.

| Egyptian training, held-out target | Frequency alone | Add record size | Full context | Gain over frequency, 95% interval |
|---|---:|---:|---:|---:|
| Maya | .583 | .574 | .568 | −.015 [−.029, +.005] |
| Linear B | .931 | .876 | .898 | −.033 [−.060, −.005] |

Why is a score of .898 disappointing? Of 71 scored Linear B signs on fewer than five tablets, **70 were ideograms**. Simply treating rarer signs as word signs did very well. The same rule matched the frequency baseline on both targets. In 11 of 12 single-source directions the full model trailed rarity. The exception, Akkadian to Linear B (.961), still trailed the size model (.971).

Randomizing target links while keeping sign frequencies and record sizes fixed gave upper-tail probabilities .950 for Maya and .985 for Linear B. Restricting swaps to records of exactly the same size gave .970 and .005. There is structure in Linear B conditional on size, but adding it to the tested model still lost to rarity. Keeping source frequencies approximately matched while shuffling source labels also gave little evidence of added value (.454 and .842). Adding shape on matched signs did not beat frequency. See [scores](results.json), [Maya controls](null-Maya.json), [Linear B controls](null-LinearB.json) and [sample audit](linearb-audit.json).

**Meaning is a separate outcome.** In Maya, the numeral test yielded .502 (36 positives among 520), versus .473 from frequency. A rough action or state test based on English glosses starting with “to ” yielded .513 (72 among 283), versus .556. In reverse these two context scores were .496 and .520. Differences in vocabulary, editorial choices and class sizes limit those probes. They supply no reliable procedure for reading an unknown commodity or amount.

**Why the earlier Maya signal can coexist with this result.** In an exploratory check on 450 signs with images and links, fitting and testing within Maya across reading groups scored about .711 with local co-occurrence factors and .575 after dropping those factors. The factors describe which signs cluster together in this particular corpus. In 100 repeated splits, giving a local model 8, 16, 32 or 64 labeled examples from separate reading groups yielded .555, .574, .614 or .640 respectively, against .589 for rarity. Adding an imported score at 64 examples gave .639. This only tests reweighting existing predictors. It does not establish a minimum number of examples for a new script. See [diagnostics](diagnostics.json) and [learning curves](calibration.json).

## 2. Changing the question to two uses of one sign

A single catalogue label can obscure a change of function. [Two Egyptian stories](EGYPT.md) show this directly. In the overlapping sample, a fixed catalogue label matched 8,075 of 8,241 phonogram uses and only 361 of 650 logogram uses. We therefore compared different roles of the same sign within the same edition. Ties get half credit. Comparisons are averaged first within a sign and text, then across texts for each sign, then equally across signs. Only groups containing both roles enter the score. The model never sees the target role labels during prediction.

The [initial occurrence test](occurrence-plan.md) produced .449 from Egyptian to Akkadian and .374 in reverse. The apparent reversal **did not replicate** on 795 additional State Archives of Assyria editions. Egyptian training gave .510 and .498. Training on the first 397 Akkadian editions gave .630 and .559. Egyptian and Akkadian are both [Afroasiatic](https://doi.org/10.1017/CBO9780511486975.002), so even a positive result here would not establish transfer across unrelated language families. See the [replication plan](replication-plan.md), [initial scores](occurrence.json) and [replication](replication.json).

### Changing both the texts and the available training labels

For each sign, we removed all its labeled focal examples from the source fit. The sign can still appear anonymously as a neighbor and in unsupervised counts. No sign-specific coefficient, reading, word boundary, image or modern translation is supplied. The original 397 editions remained the only training panel. We used 23 features covering position, local repetition, frequency, diversity of the neighbors’ own contexts and adjacent-pair statistics. A reduced version omits the last four pair statistics.

| Test set | Retained editions | Eligible signs | Full model | Reduced model |
|---|---:|---:|---:|---:|
| State Archives A | 397 | 127 | .625 | .622 |
| State Archives B | 398 | 113 | .551 | .607 |
| Royal inscriptions, first panel | 369 | 192 | .531 | .577 |
| Royal inscriptions, reserve | 382 | 186 | .579 | **.587** |

The [first royal test](royal-plan.md) required both an interval above .50 and a one-sided permutation probability below .025. It **failed** (.531, 95% sign interval .488–.572, p = .0136). We selected the simpler model after seeing earlier panels, then [fixed that choice](reserve-plan.md) before scoring the remaining 427 candidate compositions. The first three rows informed development. Only the last row tests that choice on new records. The reserve and first royal panels share a collection and may share formulas.

The reserve retained 382 editions, 111,657 labeled uses and **53,001 eligible occurrences** across 257 editions. These form 3,421 mixed sign–edition groups. Of 186 signs, 125 scored above .50. The reduced score was .5868 (95% sign bootstrap .5485–.6246, one-sided p = .0002 from 4,999 within-group shuffles). This passed both criteria. Position alone gave .479 and neighbor frequency alone .511. The paired difference from the full model was +.007 [−.036, +.051], so neither version has a demonstrated advantage over the other on the reserve.

| Reserve sensitivity, unchanged predictions | Signs | Concordance | 95% sign interval |
|---|---:|---:|---:|
| At least two examples of each role per group | 129 | .599 | .557–.639 |
| Omit ten longest editions from scoring | 163 | .600 | .557–.642 |
| Only complete five-sign windows absent from training and first royal panel | 170 | .549 | .506–.590 |

Equal weighting by edition gave .583. The last restriction weakens the result, consistent with familiar formulas helping. It also changes which cases qualify. The large number of pairs does not represent independent samples. The sign intervals condition on the fitted source and observed editions. Related texts, shared conventions, position shifts from filtered signs and a proxy for syllabic use can all affect the result. No interval accounts for all these dependencies. [Full results](royal.json) · [Reserve and restrictions](reserve.json)

## 3. What this adds

[Penn and Choma (2006)](https://aclanthology.org/N06-2030/) and [Sproat and Gutkin (2021)](https://aclanthology.org/2021.cl-3.16/) studied quantitative properties of writing systems. [Khanna and Merriam (2025)](https://doi.org/10.5120/ijca2025926075) explored Indus sign co-occurrences. The useful contribution here is a reproducible test combining two occurrences of the very same sign, a different collection and exclusion of the sign's training labels, alongside failed transfers and an explicit simple baseline. We make no claim of priority or superior performance over the field. A convincing extension would use independent annotations and a new writing tradition. No Indus readings were used as ground truth.

## 4. Sources and reproduction

- [Earlier Egyptian TLA](https://huggingface.co/datasets/thesaurus-linguae-aegyptiae/tla-Earlier_Egyptian_original-v18-premium/tree/a7ba9e9d1a74a9a0f919b024ba84dd6d643b2966) with [Unicode Unikemet](https://unicode.org/reports/tr57/) single-function entries. [Additional Egyptian sources and caveats](EGYPT.md).
- [TWKM project](https://classicmayan.org/portal/doc/246) via the [pinned Maya export](https://huggingface.co/datasets/tadad/twkm-maya-glyphs/tree/72dabc1235f2a04897b29ca861796b07db1f36b1). Sign–artifact links give unordered sets. A missing link need not mean the sign was absent.
- [Linear B edition and mapping audit](LINEARB.md). Ideograms are a working comparison class. Text editions and modern annotations vary in coverage.
- [Akkadian training panel](CUNEIFORM.md), [additional archives](REPLICATION.md), [first royal panel](ROYAL.md) and [royal reserve](ROYAL2.md). The pinned ORACC JSON via Akkademia provides explicit logographic tags. Lowercase unmarked readings are proxies for sound use. The 1,943 distinct edited sequences include 386,797 labeled occurrences across all five panels. Compositions can combine multiple physical witnesses.

Use Python 3.12, the [pinned packages](../geometry-pilot/requirements.txt), a C++17 compiler, and Noto Sans Egyptian Hieroglyphs and Linear B regular fonts in the [pilot font directory](../geometry-pilot/run.py). From this directory run the following in a fresh environment with access to the cited public sources.

```sh
python -m pip install -r ../geometry-pilot/requirements.txt
bash reproduce.sh /absolute/path/to/private-workspace
```

The [workflow](reproduce.sh) reads the pinned manifests, rebuilds the features and saves results under the workspace output directory. Use CACHED=1 when the source files including the original tablets.csv are in place. The cached run reproduced all 13 analysis JSON files byte for byte. [Checks](check.py) verified distinct IDs and sign streams, invariance to anonymous IDs and the primary rankings. A direct fit per sign and an independent AUC calculation reproduced the reserve score. Source downloads were obtained separately. The entire fresh network workflow has not been tested end to end. Raw texts, images and transcriptions remain with the source providers. Credit and reuse terms follow the linked editions.
