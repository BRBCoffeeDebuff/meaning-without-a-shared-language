# Prospective benchmark: independent writing traditions

Protocol draft v0.1 (20 Dec 2026). This is a **proposed** experiment, not preregistered and not run as part of this release. Freeze it before unlocking target evaluation labels.

## Research questions and hypotheses

H1: A source-trained model improves broad semantic-role predictions in target writing traditions over the best label-free feature baseline and the pre-specified naive priors.
H2: Broad concepts (such as measurement dimension) produce higher *baseline-relative* performance than nested finer classes (such as commodity family). Report class distributions and compatible target populations; do not compare raw accuracy across different task difficulties.
H3: Some roles will be non-transferable; calibrated abstention improves precision only if reported with coverage.
H4: Artifact and archaeological context may add information, but success using metadata alone does not demonstrate that signs themselves carry transferable information.

## Distinguish independence

- Language family, script genealogy, geography/contact, and period are separate columns. Do not conflate them.
- Cuneiform (Sumerian, Akkadian and other languages sharing the script) is one family of writing for splitting; exclude the entire cluster when held out. Shared-script transfer is a positive control.
- Egyptian, early Chinese, and Mesoamerican traditions (e.g., Classic Mayan and documented Nahuatl) are stronger independent comparisons. No claim of absolute proof of no contact; distinguish genealogical uncertainty, chronology and known diffusion. Luwian and Linear B provide intermediate comparisons with historical context.
- First use Mesoamerican labels for a blind holdout, then conduct a second independent-family test with Chinese or Egyptian held out. Reserve dedicated experts; do not train on the reserved target even in unsupervised tuning if testing zero-shot transfer. Target-only unsupervised context is a separately identified optional condition.
- Do not assume a graphemic classifier category exists everywhere. Use comparable tasks (e.g., whether an occurrence contributes to a place reference) and document structurally absent or unresolvable roles.

## Dataset specification

Unit = sign occurrence or aligned field in one artifact. Maintain unique object, inscription, design, edition, sign-family and site identifiers. A blank/unknown label is not a negative. Multiple overlapping readings are adjudicated; report inter-annotator agreement and unresolved fraction. Keep explicit provenance and permission/license for each glyph image, edition, transliteration, and label. Store raw source assets outside release until redistribution is authorized.

Create three views: (1) label-visible training corpora, (2) target occurrence features with opaque signs, no translations, semantic sign labels or gold word boundaries, (3) target gold labels held privately by an independent steward. Freeze cryptographic hashes of datasets, mappings, scripts, folds and code. Remove editor-assigned determinative brackets, capitalization, codepoints, phonetic labels, gloss-bearing IDs, Unicode character names, source-derived sign names, and any artifact ID encoding a gold role from raw-blind features. Keep a second *assisted* view with openly declared expert mapping if useful. Inspect modern pretrained vision/language models for memorized script knowledge; primary features should be auditable geometrical features computed from images, with modern models only in sensitivity tests.

## Common ontology (version it)

- Broad: place reference, personal/authority reference, counted number, measurement dimension, commodity/product, action/transaction, other/unknown.
- Nested economically grounded categories: count, mass, capacity, area, length, other/unknown; define only categories attested on both sides of a task. Product class is separate, not a child of all measurement dimensions.
- Fine: expert-approved product families or lexical referents only where independently known; separate name vs epithet, exact location identity vs place reference.
- Separate observation channels: glyph shows three strokes (observable); sign is a numeral (functional hypothesis); sign denotes 3 units (specific meaning); physical count = 3 (external evidence). No gold-derived feature construction.

## Models and baselines

Run on exactly the same eligible occurrences; use frozen source development data for feature selection and calibration.
1. Constant majority / frequency prior (target gold majority only as an explicitly labeled **oracle descriptive baseline**, not a deployable method; deployable prior comes from sources).
2. Target observable metadata-only (artifact type, region, date; no expert categories from translations). If supervised target labels are used, label this an oracle/upper benchmark, not zero-shot.
3. Geometry-only, target-internal context-only (unlabeled occurrence statistics), source-trained shape-only, source-trained context-only.
4. Combined source-trained model (geometry, distribution, carrier, archaeology), with ablations and source labels shuffled **within script/genre groups** to test whether transferable labels matter.
5. Human expert-assisted mapping and target-supervised upper benchmark labeled separately.
6. Optional HieroSA-based features with explicit pretrained-contamination disclosure and frozen version. No English dictionary, phonetics, cognates, source-target translations or bilingual texts in the main condition.

Use identical features and training budget for comparisons where possible. Require a clear source-label randomization control, metadata control, and sign-observation ablation to attribute gains to cross-tradition information rather than merely artifact cues. If a model cannot be trained without target labeling, explicitly state that it is an assisted model.

## Split and evaluation

- Lock two independent target traditions before development selection. Source tuning validates on entire source traditions, with nested leave-tradition-out if feasible.
- Group duplicates, seal impressions from the same die, manuscript copies, object and edition variants; split and resample by independent physical/design groups, not tokens. Report site/genre shift and sign-family holdouts as separate stresses. Preserve a truly new target corpus for a final test.
- Quantify counts, missingness, label coverage, class priors, macro-F1, balanced accuracy, per-class precision-recall AP and macro-AP. Use grouped bootstrap confidence intervals and pre-defined paired randomization; account for multiple testing. Report probability calibration (Brier/reliability) and coverage–risk curve; no selective result without full denominators.
- Primary endpoint proposal: difference in macro-AP versus strongest eligible source-free control, with a predeclared paired interval excluding zero and directionally positive replication on a second tradition. Select a practical minimum effect and confidence interval procedure after a power/feasibility pilot using source validation only; do not choose thresholds by target outcomes. Do not use the target gold for model selection or threshold selection.
- Power plan: estimate grouped sample size and class prevalences in source data, set minimum target independent groups and minimum per-class support before unlocking evaluation. Report underpowered results descriptively.
- H2 compare baseline-relative performance and paired labels at the common granularity; test whether broad categories help beyond class-count and prevalence differences. Explicitly publish negative and inconclusive results.

## Indus application gate

Only proceed to strong semantic claims after replication on readable independent traditions. For undeciphered inscriptions, predictions are proposals to be tested by independent measurements, secure artifact associations, demonstrably shared designs and withheld sites. Do not use a classifier trained on external translations to declare exact Indus translations. No inference about language affiliation, trade goods, ownership, taxation, prices, or unit conversion without separate evidentiary gates.

## Release checklist

- Corpus edition, license, source citation, sample and annotation protocol recorded.
- Opaque target IDs, features, gold separation and duplicate/contact controls audited.
- Full predictions and baselines deposited where rights allow, with code, configurations, hashes and seed.
- Report uncertainty, failures, exclusions, abstention, sensitivity and error categories.
- Separate development note from confirmatory paper. Review priority claims with original literature authors/field specialists.
