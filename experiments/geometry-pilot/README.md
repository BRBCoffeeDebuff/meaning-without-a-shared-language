# Pilot 1 — Does broad meaning transfer across ancient scripts?

20 December 2026. Exploratory development study, not independently blinded, confirmatory, or peer-reviewed. All scores below are for readable sign types, not individual inscriptions, and no Indus labels were generated.

## Plain-language finding

We hid the readings from a simple statistical model. It could measure the outline, complexity, repetition and other geometric characteristics of signs, but it never received a sign's name, code point, English definition, transliteration, language identification as a feature, or a target reading. The training model used data from other traditions. We additionally asked whether unlabeled sign occurrence frequency and co-occurrence on physical artifacts predict sign function *within* Maya writing.

The cross-tradition tests did not establish reliable semantic transfer. The separate within-Maya test suggested that artifact-linked distribution contains information about whether signs represent words or sounds. It is not yet evidence of context transfer between traditions, nor a model capable of reading an unknown language.

## Data and provenance

| Source | Use | Access |
|---|---|---|
| Textdatenbank und Wörterbuch des Klassischen Maya (TWKM), University of Bonn, Digital Catalog of Maya Hieroglyphs; third-party Hugging Face snapshot by tadad | 1,606 graph records, 1,098 sign records, 735 decipherment records. 1,085 sign types had usable drawings after shared-image and within-sign deduplication. English sign translations, decipherment types, and explicitly resolved references provide retrospective labels. | [Snapshot](https://huggingface.co/datasets/tadad/twkm-maya-glyphs/tree/72dabc1235f2a04897b29ca861796b07db1f36b1); [original catalogue](https://classicmayan.org/portal/signcatalog?lang=en) |
| Unicode Consortium, Unikemet 17.0.0 | 1,072 renderable Egyptian codepoints; function field rather than Gardiner pictorial class provides provisional role and logogram gloss labels. Exclude mixed, uncertain and non-matching functions. | [Unikemet](https://github.com/unicode-org/unicodetools/blob/main/unicodetools/data/ucd/17.0.0/Unikemet.txt); [UAX #57](https://unicode.org/reports/tr57/) |
| Unicode Standard and Python Unicode character database | 207 Linear B/Aegean and 968 cuneiform codepoints, from explicit syllable, ideogram, numeric and general sign name classes; numeric symbols versus controls. | [Linear B and Aegean numbers](https://www.unicode.org/versions/Unicode12.1.0/ch08.pdf); [Cuneiform](https://www.unicode.org/charts/PDF/U12400.pdf) |
| Google Noto rendered fonts | Pixel-only Old World representative sign drawings; hash-pinned in results. | [Noto fonts](https://notofonts.github.io/) |

Font-derived signs are modern standardized renderings, not matched archaeological facsimiles. Maya drawings are catalog drawings with individual credits and licenses (catalog source has mixed metadata rights); the raw data are not redistributed. Use the sources with their terms. The dataset snapshot has a source_snapshot_sha256 distinct from the SHA-256 of each processed Parquet file. Files used for this run are recorded in results.json. Total usable rows across four sets: 3,332 sign types/codepoints. Numbers of usable examples depend on the label task; unavailable labels are excluded, not assumed negative.

## Method

- Logistic regression with equal aggregate weight per source script/class; standardizer and parameters fit on sources only; no target optimization, pretrained model, codepoint, reading, or English gloss in the predictor. Deterministic seed 2026.
- Complexity baseline: aspect ratio, density, connected components, holes, edge ratio, mean stroke distance, largest component. Full geometry adds symmetry, projections, spatial grid, and orientation histogram. All features computed from cropped glyph pixels; variants of Maya signs averaged; shared images across sign numbers excluded. Geometry uses font drawings for Old World scripts and catalogue drawings for Maya.
- Semantic referents: fixed conservative exact English gloss vocabulary; use only explicit logogram definitions in Unikemet, named Linear B ideograms, and Maya signs with only documented logogram type. The four classes are animals, humans, plants/foods, artifacts. Collapse animal/human to animate and plant-food/artifacts to inanimate for the broad binary task. This is a narrow operational definition (plants are biologically alive but intentionally grouped as nonsentient goods); labels are lexical categories, not iconographic depictions. Exact matching excludes most polysemous or multiword glosses.
- Numerals: Unicode Aegean and cuneiform numeric signs versus syllables/ideograms or general cuneiform codepoints. The latter are not an exhaustively audited nonnumeric control; some may have numeric uses. Egyptian gold uses explicit number glosses vs phonemograms or concrete glosses. Maya strict numeric-only condition is retained; any-documented-numeric-function condition was added after auditing the many numeric/logogram mixed signs. Both are reported; neither is preregistered. Numeric units are sign types, not exact number readings.
- Role: known logogram or syllabic/phonetic sign; exclude known mixed types. Linear B ideograms are operationally word/concept signs but may be administrative counters rather than lexical words; that difference is a confound. Unikemet function labels are provisional and often incomplete; TWKM decipherments include varying confidence; no independent sign-use annotation at token level or expert review.
- Models trained with an entire target tradition excluded. Maya is the primary independent target; Egyptian is a reciprocal replication, though Linear B/Egyptian/Cuneiform are not treated as absolutely contact-free. Reciprocal Egyptian tests use Maya and Linear B as source (except number test, which uses Cuneiform and Linear B).
- Macro-average precision (macro-AP): mean of per-class ranking average precision. Constant scores yield 0.50 for binary and 0.25 for four categories (not conventional accuracy). Report balanced accuracy, per-class AP, confusion matrix, 199 source-label shuffles within script, 1,000 group-bootstrap intervals. Shuffles are nominal and exploratory; no family-wise correction, no claim of significance. Bootstrap groups by Maya sign number, numeric value when available, or Egyptian Gardiner stem. Groups do not capture all cognate sign-design dependencies; font domain shifts and small categories can confound.
- Within-Maya context: sign occurrence count, artifact coverage, sign-artefact incidence, co-occurrence degrees and concentration, artifact repertoire size, and 12-dimensional unlabeled SVD of incidence. Transductive features calculated using all unlabeled corpus artifacts. Five-fold StratifiedGroupKFold predictions, with known numeric values grouped, models fitted on labeled Maya training folds. This is an *in-domain* proxy, not zero-shot context transfer. No semantic label, translation, iconographic tag, artifact title, or modern language model is in the features. Unknown sign roles are excluded, and catalog frequencies can incorporate editorial selection biases.

## Results

### Source-trained transfer (macro-AP)

| Task / target | Eligible sign types | Constant | Complexity | Full geometry | Source-label shuffle p (nominal) |
|---|---:|---:|---:|---:|---:|
| Numeric-only / Maya | 591 (5 positive) | .500 | .497 | .502 | .555 |
| Any numeric use / Maya | 625 (39 positive) | .500 | .478 | .483 | .695 |
| Numeric / Egyptian | 310 (23 positive) | .500 | .808 | .598 | .175 |
| Word vs sound / Maya | 555 | .500 | .583 | .575 | .010 |
| Word vs sound / Egyptian | 597 | .500 | .528 | .528 | .280 |
| Broad animate vs other / Maya | 43 | .500 | .560 | .621 | .145 |
| Four lexical categories / Maya | 43 | .250 | .311 | .350 | .260 |
| Broad animate vs other / Egyptian | 21 | .500 | .628 | .756 | .120 |
| Four lexical categories / Egyptian | 21 | .250 | .344 | .515 | .015 |

The Maya any-numeric test has numeric-class AP .064 with prevalence .0624 and AUROC .372: no useful transfer. In Egypt the simple complexity-only numerical baseline greatly exceeds full geometry. Maya word/sound geometry outperforms source-label permutations nominally, but does not beat complexity, has balanced accuracy .516, and does not replicate in Egyptian. Broad lexical category scores are suggestive but very small and cannot establish superiority to simpler complexity features: Maya full-minus-complexity paired bootstrap CI [-.076, .204], Egyptian [-.137, .371]. The reciprocal Egyptian four-way CI is nominally positive [.015, .355], but only 21 sign types (two animals); this does not replicate in Maya and is not a confirmatory result. Four-way Maya has only one plant-food sign; class-specific performance is unreliable. Baseline-relative broad/fine performance is mixed; no established broad-category advantage.

### Within-Maya supervised context probe (macro-AP)

See followup-results.json for exact results, class-specific AP, confusion matrices and grouped OOF uncertainty. The main geometry/context/combined values are:

| Task | N | Constant | Geometry | Frequency only | Artifact co-occurrence features | All context | Both |
|---|---:|---:|---:|---:|---:|---:|---:|
| Any documented numeric role | 625 | .500 | .741 | .550 | .638 | .634 | .748 |
| Word vs sound | 555 | .500 | .621 | .577 | .697 | .698 | .700 |
| Animate vs other | 43 | .500 | .585 | .508 | .521 | .511 | .546 |

In Maya alone, the context channel gives 0.698 macro-AP on word/sound versus 0.621 for geometry. Its paired group bootstrap difference (fixed out-of-fold predictions; not model-refitting uncertainty) is +.077 with percentile 95% interval [.016, .139]. Against frequency alone (.577), the difference is +.121, interval [.071, .168]. The co-occurrence-only ablation (.697) means the signal is not explained solely by raw sign frequency. However, the artifact graph itself indirectly encodes frequency and editorial sampling, and the bootstrap is exploratory. Numeric recognition is substantially stronger when trained within the same writing system than when trained on Old World signs. Context on its own does not resolve the narrow animate/inanimate classification. Do not confuse classification of word versus sound function with translation of meaning. The within-Maya model knows some Maya gold labels during training; it is not a blind transfer result.

## Interpretation and release gate

These results support continuing the context hypothesis, not the claim of a new established cross-language translation capability. The critical next test is to obtain comparable artifact-linked sign sequences with independent gold conceptual/functional roles from at least two additional readable traditions, including Chinese and/or Egyptian, align the context representation, train only on source traditions, and reserve Maya plus a fresh second target. Compare metadata-only, frequency-only, co-occurrence-only, shape, combined, source-label randomization and source-free priors. Use genuinely independent groups, sufficient per-class support, consistent sign images and double-annotated occurrence gold. Freeze it before target-label access. Only then test broad or fine semantic category transfer and whether it adds value to Indus predictions. No Indus translation is claimed.

## Reproducibility

Python 3.12; install requirements.txt. Install the three Noto fonts listed in results.json at /usr/share/fonts/truetype/noto (or adapt FONT_DIR); compare hashes to reproduce exactly. Obtain the source files directly under their terms, or use the unexecuted convenience download.py (network access required; hash checks reject drift). The actual acquisition in this run downloaded the pinned Maya tables through the public website and the Unicode function records through the GitHub file API; no source metadata or drawings are committed. The download helper is supplied for a future rerun, not claimed tested end-to-end.

```sh
python download.py /path/to/raw
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --raw /path/to/raw --output results.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python followup.py --raw /path/to/raw --output followup-results.json
```

Published data consist of aggregate results and source hashes, not copyrighted raw catalogs. See results.json and followup-results.json for full metrics and run.py and followup.py for the algorithms and label vocabulary. This pilot was run after inspecting source schemas and target label availability; no independently held target labels or prospective power analysis. The target-use audit changed the numerical eligibility definition and is reported as a follow-up rather than hidden.
