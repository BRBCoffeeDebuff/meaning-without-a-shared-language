# What does a repeated seal tell us about a record?

**Research note · 20 December 2026 · Development evidence, not peer reviewed**

A museum has two clay tablets associated with the same seal. One lists cattle, another sheep. If part of the second text is missing, how much should we rely on the wording of the first?

**The answer depends on the archive.** At Puzriš-Dagan (Drehem), the same catalogued seal association often came with the same administrative wording even when the first animal or product changed. A second sample of records and seal identifiers reproduced an advantage over locally matched comparisons. At Umma the same test gave no reliable advantage. The best interpretation is a useful clue for finding parallels in one archive. We have no basis to attribute a universal function to seals or to identify a particular official from a mark.

Three qualifications matter. The two archives record different mixes of goods. Some catalogue numbers stand for reconstructed inscriptions on seals. And most of the signal at Drehem concerns livestock. When we demanded very clean evidence of a single item on each tablet, only two seal groups in the second Drehem sample still allowed the comparison to change under shuffling. That check was inconclusive.

## A concrete case

The pinned [CDLI catalogue and transcriptions](https://github.com/cdli-gh/data/tree/d66b12b065af39a57d640576b4c7e098db5dac7f) associate [P106243](https://cdli.earth/artifacts/106243) and [P102506](https://cdli.earth/artifacts/102506) with S000518. The first begins with cattle, the second with sheep. Both contain the disbursement expression *ba-zi*. Another associated text, [P106265](https://cdli.earth/artifacts/106265), has a lamb term and the different expression *šu ba-ti*. These examples illustrate both the regularity and its limits. They were selected after analysis. S000518 is a composite seal entry. Its underlying witnesses require independent examination.

## What other researchers have established

[Liu, §1.5.3](https://archiv.ub.uni-heidelberg.de/volltextserver/19005/1/Liu_PhD%20dissertation.pdf) describes recurring formulas for animal movements at Puzriš-Dagan. [Widell](https://aror.orient.cas.cz/index.php/ArOr/article/download/408/72/) traces an official and his seal across documents. [Englund](https://cdli.earth/articles/cdln/2014-4) explains how the CDLI composite seals are constructed. [Di Ludovico and Pieri](https://www.archcalc.cnr.it/indice/PDF22/AC_22_DiLudovico_Pieri.pdf) analyzed sealing practices, objects and imagery. [Kulikov, Anderson and Veldhuis](https://doi.org/10.21428/f1f23564.6da394df) classified Drehem texts computationally.

The proposed contribution is a quantitative comparison of how well that association survives a change of recorded item, time and publication, including a second test on separate seal identifiers. This has practical consequences for matching fragments with potential parallels. We do not assert that this is the first analysis linking seal use to written administration.

## How the test works

1. Take Ur III administrative records in the [August 2022 CDLI snapshot](UR3.md). Require a single usable catalogue seal number and a distinct tablet body and legend. Use the numbers only for grouping. Remove seal and envelope text before finding expressions. The counted item and administrative formula come from the tablet body.
2. Take the first recognized good immediately following leading numerical groups on a line. Twelve item terms occur in the first panel. The label describes the first qualifying item, even if the tablet lists more. Use exact, intact transliteration tokens. Record the set of nine candidate expressions present, including verbs, role markers and explicit reference to sealing. At least one is required. The [label code](labels.py) gives all rules. This is an observable proxy for administrative wording and is coarser than a specialist reading.
3. Pair documents with the same site and seal root but different item labels. A pair agrees when its two expression sets are identical. Average within each seal group and give every group equal weight. This matters because a single group supplied 24,984 of the first panel’s 35,820 pairs. The 87 groups give a better sense of the sample than the raw number of pairs.
4. For each comparison pool, calculate the expected match from its expression frequencies. The two documents have different goods, so they belong to distinct pools. Shuffle the expression sets within pools 4,999 times for a one-sided test. Resample groups 10,000 times for 95% intervals on the excess over the exact expected value. The intervals condition on the selected documents and comparison pools. Neither procedure removes dependence among scribes, people or related transactions.

### How much of the archive contributed?

| Screen | First panel | Second panel |
|---|---:|---:|
| Eligible after source and overlap rules | 12,691 | 6,376 |
| Known site, regnal year and distinct normalized body | 10,499 | 5,972 |
| Both an item and a formula recognized | 2,522 | 692 |
| Documents entering different-item pairs | 865 | 457 |
| Site and seal groups entering pairs | 87 | 53 |

The two panels share no P numbers or S roots. The first excludes all 1,422 Sumerian documents and 263 seal roots from the project's earlier Study 195. The second uses other documents from the 263 roots that were originally excluded. It removes original Study 195 documents and matching normalized bodies from either previous sample. Both panels draw from the same published archive. They cannot supply external validation of the catalogue or guarantee physical independence.

## What survived

**First test.** Under the [initial plan](plan.md), matching site, exact regnal year and item gave 47.4% observed agreement versus 35.3% expected, an excess of 12.2 percentage points (95% interval 4.7–19.9, permutation p = .0002). This passed the planned criteria. Omitting the word for sealing and requiring another marker left 47 groups and 37.8% versus 25.6%. Restricting to different broad commodity families gave 44.5% versus 36.2%, with an interval spanning zero. See [first results](results.json).

**Why the pooled result needs caution.** Adding the modern publication series to the matching rule raised the expected agreement to 46.9%. The remaining 0.6 point advantage had an interval of −3.4 to +4.5. This control can also make comparison impossible. Only 286 of 865 paired documents had another formula available for exchange in their pool. Even subdividing randomly into groups of the same sizes would raise expected agreement to 43.2%, because a label is more likely to be drawn back onto its original document. That value is an analytic expectation, not a second archaeological observation. Requiring a different seal to be available on both sides left just 16 groups. Publication may track collection history, ancient administrative organization, or both. See [diagnostics](controls.json).

**The archive-specific prediction.** We observed a difference between the two largest participating archives in the first panel. We then [recorded the direction and threshold](replication-plan.md) before scoring the second. The next table always matches item, site, year and publication series. The active column counts seal groups with at least one paired document whose label can change in a shuffle.

| Panel | Archive | Groups | Active | Observed | Expected | Excess, points |
|---|---|---:|---:|---:|---:|---:|
| First, exploratory | Drehem | 29 | 19 | 37.7% | 29.8% | +7.8 |
| First, exploratory | Umma | 44 | 17 | 55.4% | 58.3% | −2.9 |
| Second, fixed contrast | Drehem | 14 | 12 | 47.1% | 38.1% | +9.0 |
| Second, fixed contrast | Umma | 32 | 10 | 34.0% | 34.9% | −0.9 |

Rounding is applied after calculation. The second panel difference in excess agreement was **10.0 percentage points** (95% group interval 5.0–15.4). Its permutation p = .0002 tests the stronger null of exchangeable wording in both archives. It does not test equality of two nonzero underlying effects. Without publication matching, the difference was 16.9 points with an interval from −0.8 to +35.3. Sparse pools differ between sites. These figures do not prove that the two administrations operated differently. [Second panel results](replication.json)

### How far does the Drehem result extend?

- Removing the most prolific seal group from each Drehem panel gave excesses of 6.7 and 8.9 points. Restricting to livestock labels gave 9.4 and 8.9. [Archive checks](archive_checks.json)
- Requiring no recognized item tokens in common anywhere in the two bodies reduced the Drehem excesses to 3.0 and 5.5 points. The first interval crosses zero. Unrecognized goods may remain. [Disjoint-item check](disjoint.json)
- Requiring one recognized kind of item throughout, with no further numerical group in a leading quantity line and no unrecognized head on such a line, left 15 and 6 Drehem groups. Only five and two respectively could change under the shuffle. The excess was +5.7 and −0.6 points. **The single-product claim did not replicate.** [Stricter item check](clean_items.json)
- The publication-matched excess cannot be cleanly compared within livestock between sites. In Umma only three first-panel and five second-panel livestock groups could change in the shuffle. More independent matched cases are needed.

## Could this help read a damaged record?

In a retrospective test we hid each later formula. One rule guessed the most frequent formula used in earlier regnal years with that seal and a different first item. A competing rule used other seals with the same item at the same site. Both rules had to be able to answer. Ties split credit. We averaged within seal and then across seals. The item-based rule is an important baseline because different goods were handled in different ways.

| Archive and panel | Scored documents / seal groups | Earlier seal | Earlier item | Item, most recent available year |
|---|---:|---:|---:|---:|
| Drehem, first | 231 / 19 | 32.0% | 11.9% | 29.5% |
| Drehem, second | 203 / 13 | 46.8% | 14.2% | 10.3% |
| Umma, first | 443 / 33 | 54.8% | 62.6% | 67.8% |
| Umma, second | 119 / 29 | 39.0% | 38.7% | 40.4% |

The seal-based score in Drehem remains under half. Against the more recent item baseline, the first Drehem gain is just 2.5 points and too uncertain to establish an advantage. Pooled over the first panel, the two original methods scored 46.0% and 44.8% under equal seal weighting. The site breakdown and alternative baselines are exploratory. This suggests testing which earlier records to inspect first, with a specialist checking any proposed restoration. [Temporal comparisons](forecast_checks.json)

## Related tests and reproduction

- [Persepolis](PERSEPOLIS.md) offered a separate test of seal placement. The planned layout-only test failed.
- [Indus stroke arrangements](../indus-strokes/README.md) are an independent investigation. These results supply no reading of an Indus sign.
- [Run the analysis](reproduce.sh) with Python 3.12, NumPy 2.3.5 and a writable workspace. From this directory use `bash reproduce.sh /absolute/path/to/working-directory`. The extractor needs the two pinned CDLI files, downloaded if absent. The Persepolis calculations use the included derived tables. The script compares the outputs against the published JSON, with exact file comparison intended for the reference environment. Small numeric differences are possible on other platforms. [Independent SQL checks](check.py) recompute the primary and publication-matched scores and verify separation of the panels.
- The source CDLI catalogue and ATF text remain with the editors. [Input audit, rights and fields](UR3.md) · [Exclusion register](exclude195.txt). Results are reported as exploratory research. There is no general language-decoding claim.
