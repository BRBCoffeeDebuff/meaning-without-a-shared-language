# When do three tall strokes recur in Indus inscriptions?

**A specific arrangement of signs predicts a hidden sign.** In catalogue order, put 520 on one side of a single covered position and either 705 or 706 on the other. All 38 eligible complete examples have 033, a group of three tall strokes, under the cover. Eight readable examples on otherwise incomplete fields agree. Those eight repeat familiar surroundings. We found no eligible single-line field with that exact gap marked 000 or 999 to restore.

The codes identify shapes. Three strokes might belong to a fixed expression or a conventional way of forming a larger sign. This test cannot tell us whether the strokes counted anything, whether a group was a word, or which language people spoke. The sample comes from historical catalogues. Every new rule here was explored after inspecting data and needs an independent check on the objects.

## What was already known?

[Yadav and colleagues (2010), Figure 10 and Table 3](https://doi.org/10.1371/journal.pone.0009506) reported M336–M089–M211 as the most frequent triplet in their sample, with 34 occurrences. Our crosswalk checks point to that familiar sequence in reverse catalogue order, with variants merged. The two counts come from different editions and inclusion rules. They should neither be added nor treated as independent confirmation.

Our narrower question concerns exceptions. When a tall group is followed by 705 or 706, do the exceptions survive away from a field edge? We also try to identify the middle sign without being told that it must be a stroke. [Rao and colleagues (2009)](https://doi.org/10.1073/pnas.0906237106) already demonstrated prediction of missing signs. We offer object-level checks and comparisons to simpler rules. The frequency of this triplet and the idea of predicting gaps are established results.

## What changes with the question?

[Study 147](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow/blob/cff00304eaff053989f1c6a38eb8d705b2e79ed6/docs/studies/147-crossing/README.md#L34-L50) asked how many strokes to expect **if a tall stroke group is known to be present**. We reconstructed both published position lists exactly, including all 427 positions and 315 graded Fair or better. The following comparisons count the actual occurrences of 033.

| What is known on a complete field? | Before 705 or 706 | Before other signs |
|---|---:|---:|
| A tall group occurs | 87/90 | 43/337 |
| A tall group occurs and the pair touches a line edge | 12/15 | 29/151 |
| A tall group occurs and another sign survives on each side of the pair | 75/75 | 14/186 |
| Same interior test, no 520 anywhere in the field | 39/39 | 13/170 |
| Same interior test, any stroke height allowed | 75/78 | 14/545 |
| Same interior test, any known sign allowed | 75/100 | 14/3,109 |
| One covered sign follows 520, including cases ending in the next sign | 38/38 | 3/116 |

The 38 positions represent 36 different lines. Mohenjo-daro supplies 26 positions, Harappa nine, Dholavira two and Lothal one. There are 49 hits in 115 other positions immediately before 705 or 706 that have an identifiable preceding token, including cases in which 520 could not fit. The pair 033 plus 705 or 706 occurs at only 87 of **160** total appearances of 705 or 706, including seven at the start of a field. The reverse adjacency occurs zero times. The plain sign 700 instead has 033 before it twice and after it 11 times in 62 occurrences. These are catalogue directions, without a claim about ancient reading order. See [opportunities](results/opportunities.csv) and [all contrasts](results/comparisons.csv).

## Controls for copying, layout and physical setting

* **Layout.** An interior comparison matching site, carrier type, exact line length and index of the strokes has 24 strata with both types of example. The counts are 55/55 versus 3/86. Weighting each comparison rate by its stratum's target count gives 2.5 expected hits among 55. Requiring both outer signs to match too leaves **no** comparable strata. The data cannot isolate the influence of the following sign from the complete formula. [Matched counts](results/matched.csv)
* **Overrepresented examples.** The 75 complete interior targets reduce to 52 different combinations of outer signs after pooling 705 and 706 and masking the tall strokes. There are 67/67 on seals and 8/8 on tablets, 61/61 graded Fair or better, 23/23 outside Mohenjo-daro and only 3/3 outside both Mohenjo-daro and Harappa. These overlapping checks share objects and formula families.
* **Fields excluded from the original score.** In otherwise incomplete single-line fields, the same interior rule gives 15/15 versus 2/33. Removing any event linked by key or known catalogue label to a complete field leaves 14/14 versus 1/29. Also removing four-position patterns seen in complete fields, with the stroke hidden and 705 and 706 pooled, gives 5/5 versus 0/16. **All five are graded Poor.** Check photographs of C-64, H-131, H-136, H-383 and M-1355 first. Without requiring both outer signs, only 25/29 tall groups agree. The exceptions are C-35, H-1502, M-2004 and key 5564. [Object audit](results/incomplete_audit.csv)
* **Short strokes.** The three short-group cases before 705/706 are two 002 tokens and one 001. None is 003. Counting all strokes together obscures a graphic distinction. The appearance of differently coded signs can depend on preservation and editorial choices.

## How unusual is the 520 prediction?

We scanned all 2,696 ordered pairs of signs enclosing one known token in complete fields. Of 46 pairs observed at least ten times, six give a single answer every time. The threshold is exploratory. The six are 741–060–920, 520–033–705, 520–033–706, 090–740–220, 090–740–100 and 520–220–415. Their 100 complete positions have 22 readable parallels among 969 intact three-sign windows on otherwise incomplete fields. All 22 agree, including 21 with separate keys and labels. **The most frequent answer from the right-hand sign alone also gets 22/22 on this selected subset.** The left-hand sign alone gets 19/22. This gives a small list of consistent candidates with limited coverage.

Across all 46 frequent pairs, using both neighbors yields 79/180 correct versus 56/180 using only the right and 54/180 using only the left. All rules use the most frequent central sign among complete three-sign windows. Ties count as misses. On the 152 cases with unique answers from all methods the corresponding scores are 78, 52 and 53. Selection, dependence among overlapping windows, common workshops, repeated impressions, and catalogue reconstructions preclude reading these as prospective accuracy. [All 46 contexts](results/frequent_frames.csv) · [Summary](results/summary.json)

## A separate transcription of overlapping objects

[Mahadevan's 1977 concordance](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan), printed pp. 39–44, is represented in a [198-row reviewed transcription](https://github.com/chinmaymk/indus-script/blob/3d33c818cc1e136c8082ce96b5302b61ef0cefc2/data/processed/m77_verified/corpus_v5.json). A [provisional sign crosswalk](https://github.com/chinmaymk/indus-script/blob/3d33c818cc1e136c8082ce96b5302b61ef0cefc2/data/processed/candidate_crosswalk.csv) maps M336 to **four** codes 704–707, M089 to 033 and M211 to 520. In the normalized printed order M336 occurs 26 times, including 12 followed by M089. The reverse adjacency has zero examples. All ten exact M336–gap–M211 windows have M089 between them.

We looked up these 12 reference numbers using the [object register](https://github.com/tejesh-raut/indus-valley-script/blob/8dc5837469bc6694c05f9b310eee90b08399df9e/data/texts.js). Each linked to one key with the corresponding reversed pair or triple in the [face-indexed transcription](https://github.com/yajnadevam/lipi/blob/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv). Eleven occur in complete fields and one on the damaged M-1662. This checks the local pattern against an edition that merges the two variants. It is a one-way check of agreement on the same objects. It establishes neither independent archaeological replication nor the correctness of a 705 versus 706 distinction. [Reference audit](results/edition_audit.csv)

## Methods and reproduction

Run `python3 analyze.py` using Python 3.10 or later and the standard library. It downloads the five pinned public inputs into `.inputs/` if absent, verifies SHA-256 checksums and writes the aggregate tables and small object audits to `results/`. Alternatively provide the five files named in [the script](analyze.py) via `--inputs PATH` and select a different output directory with `--out PATH`. The Javascript export is parsed as JSON data. Only catalogue codes and physical metadata are used. Translations in the source play no role.

Following [the original code](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow/blob/cff00304eaff053989f1c6a38eb8d705b2e79ed6/tools/crossing.py) and [published scoring file](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow/blob/cff00304eaff053989f1c6a38eb8d705b2e79ed6/docs/studies/147-crossing/transfer.csv), we exclude key 6000, unknown sites and fields containing the motivating 740–390–590 sequence. First-row metadata identify each key. Complete fields require complete=Y, plus signs at both ends and hyphen-separated three-digit codes excluding 000 and 999. In the extension, other single-line fields can have broken edges and unknown codes outside the scored window. Slashes and compound punctuation are excluded. Only known tokens can be scored. Interior means a known token before the candidate and after its neighbor. Tall means 031–039 and short means 001–009. One observation is a position in a distinct field sequence at a site. Repeated exact copies at one site count once. A line can contribute several positions. Matched comparisons exclude site/sequence combinations with ambiguous media. Comparisons use descriptive counts because this is a retrospective analysis of overlapping records.

The strongest next test is to have separate readers classify the covered sign on photographs without seeing the flanking signs, record ambiguous marks, and compare to the frozen predictions on new designs. A clear non-033 between 520 and 705 or 706 would break the observed rule. A securely identified quantity on the object would be needed for a numerical interpretation.
