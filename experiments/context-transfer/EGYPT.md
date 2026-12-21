# Egyptian cross-checks

The main experiment uses the TLA corpus for sign co-occurrence and Unikemet for sign functions. Two other sources let us test how much our conclusions depend on the subject matter and catalogue conventions. The Pyramid Texts supply sign contexts. Two literary narratives, *The Shipwrecked Sailor* and *Westcar*, supply annotations for individual appearances of signs.

## What the sources measure

[Roberto A. Díaz Hernández and colleagues, UD-EPC, release 2.19](https://github.com/UniversalDependencies/UD_Egyptian-PC/tree/1d3ac884bb91fbd227858e701b4225d5c62c534d) supply the Old Egyptian Pyramid Texts. The source is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We extracted only the hieroglyphic spellings for sign features. We used the title, king, edition and spell identifiers to group the material. For each spell we selected the version with the most retained signs, after excluding marked restorations, missing spellings and signs outside U+13000–1342F. When a multiword token has a surface spelling we skip the component spellings. The 3,714 Pyramid Text sentences yield 574 distinct spell contexts, 489 sign types and 85,576 sign tokens. Restricting the corpus to Unas yields 227 spell contexts, 393 types and 25,666 sign tokens. The inscriptions come from six royal pyramid collections. Some have TLA references. They form a sensitivity check within Egyptian, and overlap with the main TLA corpus is possible.

[Mark-Jan Nederhof's St Andrews corpus, PhilologEg 0.5.14](https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/align/download.html) supplies the orthographic annotations. The [guidelines](https://sites.cs.st-andrews.ac.uk/people/mn31/egyptian/unicode/annotation.html) explain the uses of phonograms, logograms, determinatives, typographic symbols and other types. Sign codes are normalized, certain transpositions are reordered and selected marks are omitted. Any local sequence test inherits that editorial intervention. We read only the two named XML resources from the hash-verified ZIP/JAR. No Java code was executed.

The stories contain 13,589 sign positions across 308 sign types. Each single-sign span with one direct assignment as phonogram or logogram gets a 0 or 1. All other positions stay in sequence with empty labels, including symbols in multi-sign assignments, other functions, missing annotations and overlapping annotations. Document order supplies the sequence, with no word boundaries in the exported file. This retains 8,271 phonogram and 885 logogram observations across 210 types. Of these, 2,535 positions belong to 29 types documented in both roles. The same written form can carry different functions.

## Can one catalogue label stand in for all uses?

We compared [Unikemet](https://unicode.org/reports/tr57/) labels from the main experiment to St Andrews annotations. In the strict type-level comparison, 125 types have a single direct phonogram or logogram function in every observation, including 36 logograms. Of those, 119 also have a catalogue label. The sources agree on 104/119 (87.4%). After requiring at least two observations, they agree on 87/97 (89.7%). These are selected subsets that exclude mixed functions.

A different picture emerges when each eligible position counts. Where both sources give a label, the catalogue agrees with the narrative on 8,075/8,241 phonograms (98.0%) and 361/650 logograms (55.5%). This asymmetry matters when an assessment uses only the catalogue. A sign can have several uses even if a particular catalogue entry lists only one. Disagreement here may reflect incomplete cataloguing, different conventions or genuine variation in usage.

## Does a fixed score for a sign predict uses in another genre?

As an exploratory check we trained the same models separately on Maya and Linear B. The Egyptian input was each sign’s distribution in the Pyramid Texts. We then scored the signs against their direct documented uses in the two literary narratives. Each sign gets a single score across all appearances. This measures performance under the frequency distribution of the stories and cannot distinguish different uses of the same written sign.

Pyramid features are available for 183 sign types, covering 8,469/9,156 eligible positions, including 7,820/8,271 phonograms and 649/885 logograms. This unequal coverage limits the test. The following scores are macro-average precision, averaged over the two roles. The reference ranks signs by source-fitted frequency. The last column gives the 95% percentile interval for the difference between context and frequency across 2,000 paired bootstrap draws by sign family, conditional on the fitted models.

| Training | Story | Frequency | Frequency and size | Context | Context gain interval |
| --- | --- | ---: | ---: | ---: | ---: |
| Maya | Both | .612 | .603 | .608 | [−.017, .017] |
| Maya | Shipwrecked | .660 | .664 | .663 | [−.020, .033] |
| Maya | Westcar | .602 | .591 | .597 | [−.020, .015] |
| Linear B | Both | .612 | .486 | .478 | [−.192, −.078] |
| Linear B | Shipwrecked | .660 | .465 | .452 | [−.288, −.135] |
| Linear B | Westcar | .602 | .498 | .491 | [−.177, −.053] |

Here, co-occurrence features from the Maya model add no clear gain over frequency. The Linear B model loses performance in both narratives. The check uses a separate source of sign annotations and a separate Egyptian feature corpus. Only two narrative witnesses are available, so the intervals cannot establish how these results would generalize to other stories or genres.

## Reproduction

Use the same Python environment and workspace as the main experiment. From the experiment directory, after obtaining the main corpus inputs, run the following commands.

```sh
python egypt_ud.py "$WORKSPACE/inputs_egypt"
python egypt_roles.py "$WORKSPACE/inputs_egypt"
python label_audit.py "$WORKSPACE" > label_audit.json
python story_check.py "$WORKSPACE" story_check.json
```

The code verifies source hashes before parsing. See `label_audit.json` for overlap and class counts and `story_check.json` for per-class average precision, coverage and the fixed-score checks. Keep raw files and source-derived story sequences in the local workspace.
