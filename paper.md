# Meaning without a shared language: learning broad semantic roles across ancient writing traditions

**Exploratory research note · 20 December 2026 · Version 0.1 · Not peer-reviewed**

> **Version 0.3 companion research.** [Administrative wording across two Ur III archives](experiments/seals/README.md) examines whether a seal predicts a recurring procedure when the product changes. The association varied by archive. [The Indus study](experiments/indus-strokes/README.md) tests the boundaries of an already known three-sign sequence. Neither investigation assigns an Indus lexical meaning.

> **Follow-up in version 0.2.** The original development note is preserved below. The [new experiment](experiments/context-transfer/README.md) found that simple sign frequency outperformed the transferred context model in Maya and Linear B. A narrower within-Akkadian test reached 58.7% concordance on new royal inscriptions, with a 95% interval of 54.8–62.5%. It distinguishes two uses of a sign without identifying a word. See the linked report for the failed initial tests, the model change and the fresh evaluation.

## Abstract

Can a reader recognize what an inscription is about before knowing a single word of the language? Humans living in separate civilizations face recurring problems: identifying places, recording quantities, counting goods and naming authorities. Their writing systems sometimes represent these concepts with visual components or positional information. Prior scholarship has documented these conceptual similarities and computationally identified classifier signs within individual scripts. We investigate the narrower predictive question: how far can a rule learned from readable inscriptions rank or classify semantic roles in an unfamiliar writing tradition without a shared sound system, a dictionary of correspondences or a bilingual text? In retrospective development studies, landscape features improved geographic-name ranking across selected Egyptian, Sumerian, Akkadian and Hieroglyphic Luwian datasets; a separate Mycenaean Greek screen recovered 11 of 13 broad measurement dimensions, versus 7 of 13 for a majority guess, while six product families tied the majority at 4 of 13. Several cross-script role, unit, and name tests failed. These observations are preliminary, not proof of blind transfer: target annotations, selection and shared writing traditions may explain some gains. We propose a benchmark withholding entire writing traditions, comparing visual, contextual and source-transfer models, and explicitly measuring where the model must abstain. If validated, the method could aid comparative linguistics and archaeological interpretation, including work on the undeciphered Indus inscriptions, without claiming to read their language.

## 1. The problem, from first principles

Written marks do several things. A mark may spell a sound, represent a word, qualify a word's meaning, denote a number or index a record. A drawing of a fish may denote fish, a fish-related occupation, a sound in a rebus, an emblem or something else. The drawing alone does not establish which function it serves.

Imagine discovering hundreds of inscribed clay tags, some attached to containers and others found in buildings. The tags use an unknown writing system. A historian may be able to distinguish repeating identities from varying quantities; a computational system can test whether a proposed role predicts other inscriptions. But being able to identify **a place-name field** is not the same as identifying **which place** is named. Recognizing **a measure of capacity** is not the same as recovering its numerical value, unit, or conversion rate.

We call the proposed capability *cross-writing-tradition semantic inference*: assigning a ranked, uncertain category to an occurrence of a written sign or sequence using regularities learned in readable source traditions and independently observable features of the target. We use “semantic” in the limited sense of what kind of information a mark might convey or what function it performs; it is not automatic translation. Script identity, spoken-language family, transmission/contact, and chronology are different variables. Sumerian and Akkadian are linguistically distinct but share cuneiform, so their transfer tests do not establish independent script invention. The wider question is whether useful signals survive exclusion of the target's entire script tradition.

## 2. Standing on prior research

The underlying intuition is not new. Regier, Khetarpal and Majid [R1] modeled shared conceptual structure as a graph and tested accommodation of categories in another language. Yang Xu and colleagues [R2] used independent conceptual association measurements to predict how often two meanings share a word across approximately 250 languages. Kiela, Vulić and Clark [R3] showed that images can supply a common representation for lexical induction; their task uses labeled images of known words rather than anonymous ancient inscriptions. These precedents motivate a shared conceptual representation without implying that glyphs are universally equivalent.

Research on ancient scripts is closer still. Goldwasser and Handel [R4] synthesize work on semantic and other graphemic classifiers in Egyptian, Chinese and Sumerian; a classifier can help distinguish the kind of meaning associated with a word. Yanru Xu and Goldwasser [R5] compare Egyptian and Chinese classifier functions. The iClassifier program combines annotated corpus data and shared conceptual labels; Nikolaev and colleagues [R6] used supervised Egyptian sequence-labeling models to identify classifiers. They report a decline when the model is applied to a different period and genre. Their work addresses recognition of classifier functions within Egyptian, not a blind test of semantic categories across independently developed writing traditions. We should use their annotation conventions and learn from their observed domain shift.

Luo and colleagues' 2026 HieroSA [R7] learns stroke-level representations that generalize across hieroglyphic forms. Its semantic-related retrieval examples use candidates drawn from the same script (Appendix I.2); nevertheless it is an important precedent for cross-script structural representations. Our proposed benchmark could use comparable stroke features, but would test whether the source-learned relationship between shape/context and a semantic role predicts independent target labels. Luo, Hartmann and colleagues [R8] use sound-change constraints, segmentation and cognate alignment for decipherment of undersegmented scripts. That method addresses a distinct problem and is a complementary comparator rather than a baseline that our work supersedes.

Indus research has already tested statistical structure [R9], debated the inference of linguistic status from such statistics [R10], and developed hypotheses about meaning and administrative data-carriers [R11]. We do not claim priority over those ideas or intend to settle whether Indus inscriptions encode speech. Our intended contribution is a controlled predictive assessment of the added value of source-derived semantic associations, separating this from similarity, within-script reconstruction and artifact-type priors.

**Novelty judgment.** The literature checked so far establishes visual, conceptual and classifier precedents. We did not locate a directly matching published benchmark in which an entire ancient writing tradition is withheld and source-derived roles are tested without target glosses, target-specific anchors or phonetic/cognate information against strong context-only baselines. This is a bounded literature finding, not a claim of first discovery. The full Xu–Goldwasser article could not be inspected in this review; related recent papers and dissertations need follow-up. The precise result we can currently contribute is a documented set of exploratory contrasts (successes, failures, and sensitivity to specificity) and a concrete validation plan.

## 3. What is the proposed capability?

1. Represent a sign and its occurrence with observable features: strokes, shape, layout, neighbors, repetition, inscription length, and physical carrier. Archaeological features such as vessel type or measured mass are separate inputs, not inferred labels.
2. Train category-level predictors on deciphered material using expert-labeled occurrences: for example place reference versus other uses, measurement dimension versus commodity family, or a name versus an epithet.
3. For a genuinely unseen target tradition, replace sign identifiers with opaque IDs. Do not give the predictor target glosses, transliteration conventions that encode the answer, translated word boundaries or bilingual correspondences. Use a separate set of experts to establish evaluation labels.
4. Return a shortlist, confidence and supporting observations, or abstain. Compare to the source-free target context and shape baselines on the same eligible occurrences.
5. Look for new independent evidence. For a vessel label, chemical residue, measured capacity or a secure archaeological association can test the meaning; a findspot is not automatically the production origin.

This is a design for a testable capability, not yet a deployed general-purpose reader. In particular, the model cannot recover an arbitrary personal name, absolute unit size, pronunciation or exact translation simply because a broad category is predicted.

## 4. Observations from the development graph

The evidence base is the project's research graph, studies 160–193 (development snapshot dated 20 December 2026), linked to the earlier [Indus workflow](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow). The release includes an index of all 34 studies and 184 linked test-result nodes (including non-transfer and negative tests), selected aggregate metric records, and a table manifest. The graph records aggregate results, not the original executable pipeline in this release. No results below were independently re-run from raw corpora; their summary arithmetic is reproducible here and the original table identifiers are preserved. These studies are not a random sample of all possible methods and are not an untouched replication set.

### 4.1 Geographic categories: Study 160

Egyptian N025 and cuneiform KUR are useful comparative examples: a landscape-associated sign can occur in a geographical name, as part of an ordinary word, or in other uses. A sign depicting land does not always identify a named location. Study 160 ranked editorially labeled geographic names using broad family and landscape features. The following table reports weighted average precision (AP), not accuracy. AP rewards ranking true examples ahead of other candidates; a constant ranking has expected performance approximately equal to the positive rate (here the reported baseline).

| Training corpus | Target | Reported n | Baseline AP | Family AP | Landscape AP |
| --- | --- | ---: | ---: | ---: | ---: |
| Sumerian + Akkadian | Egyptian | 6,805 | 0.03114 | 0.16735 | 0.17118 |
| Egyptian | Sumerian | 2,192 | 0.10067 | 0.41765 | 0.40454 |
| Egyptian | Akkadian | 1,624 | 0.33559 | 0.59359 | 0.56892 |
| Sumerian | Egyptian | 6,805 | 0.03114 | 0.12630 | 0.17118 |

The landscape rule for Egyptian scores identically across training variants; this is a warning that a fixed hand-mapped cue, not learned cross-script knowledge, may explain the improvement. Also, land or hill features may include semantics implicit in Unicode descriptions or a scholar's classifications. We do not know whether the feature construction was target-blind. The model's weighted Brier score for the Egyptian landscape rule (0.06678) is worse than the Sumerian + Akkadian baseline (0.05890), illustrating that ranking and probability calibration differ. The Luwian landscape rule scored AP 0.73684 versus 0.41176 prevalence on just 34 cases; a tiny, selected set cannot establish generalization. The unsegmented wider-context model did not consistently improve: in the 25,020 Earlier Egyptian observations, context AP 0.00691 trailed baseline 0.01093. See [data](data/study160-161-selected-metrics.json).

This is a quantified contrast in development data, not evidence of a fully blind multi-language decoder. The graph links source corpora including TLA, the Akkadian RIAO treebank, the CDLI Ur III corpus and eDiAna; [source index](data/study160-source-index.csv).

### 4.2 Granularity of economic meaning: Study 193

This is a direct test of the idea that broad categories may travel better than exact references. The research graph's 36-row transfer table compares six methods, two targets (dimension and family), and three languages. For the subset recorded as “unshared,” the reported counts are:

| Target language | Broad dimension (hits / terms) | Majority | Product family (hits / terms) | Majority |
| --- | ---: | ---: | ---: | ---: |
| Mycenaean Greek | 11/13 (84.6%) | 7/13 (53.8%) | 4/13 (30.8%) | 4/13 (30.8%) |
| Sumerian | 14/29 (48.3%) | 15/29 (51.7%) | 3/29 (10.3%) | 10/29 (34.5%) |
| Akkadian | 14/30 (46.7%) | 15/30 (50.0%) | 3/30 (10.0%) | 10/30 (33.3%) |

The Mycenaean Greek broad score is encouraging; the other broad scores are below their majority baselines. All three family tests tie or underperform the majority. Greek macro score (= reported macro average) is 0.6667 for dimension and 0.1667 for family. These are uneven category distributions, very small numbers of terms and a retrospective development screen. The graph summary describes the unshared condition as without anchors; the full feature-construction and exclusion procedure needs reproduction from the original research code. Other variants are included in the CSV so readers can see the effect of changing method. Data: [study193-transfer.csv](data/study193-transfer.csv); graph evidence IDs and original table manifest included. No new statistical significance claim is made; the graph's reported permutation values are preserved but the randomization procedure and multiple comparisons have not been independently audited.

### 4.3 When transfer fails: Studies 161, 173, 178, 184, 185, 189, 192 and 193

| Test | Development result | What it limits |
| --- | --- | --- |
| 161 cross-script P/D/DL role-ranking | None of three tasks passed the stated gate. | Context is not a universal classifier. |
| 161 masked-sign restoration | Neighbor counts beat frequency and position in four readable corpora and three Indus comparisons. | This is within-script reconstruction, not semantic transfer. |
| 173 classifier / unit | 93.7% balanced classifier accuracy within Sumerian; 82.5% to Akkadian; unit scores 48.7% and 50%. Indus apparent 66.6% fell to 55.0% after repeat-cue collapse. | Cuneiform-sharing and duplicate cues can inflate results; a predicted category is not a unit conversion. |
| 178 bilingual legends | 50/57 overt epithets uniquely recovered; 0/57 personal names; eleven missing epithets reduced full coverage. | Functional recovery can differ sharply from names; bilingual data are not independent transfer. |
| 184 unfamiliar-head name formula | 15 exact among 17 answered, but 115 targets (13.0% exact overall; 14.8% coverage). | Selective precision without coverage overstates usefulness. Shared cuneiform. |
| 185 Sumerian→Akkadian words | 12/20 recovered, six after removing shared words. | Shared vocabulary and script support performance. |
| 189 word test | Balanced accuracy 0.723 Akkadian; 116/1,404 positive calls correct in later Egyptian; stated transfer gates failed. | A cross-domain result can collapse. |
| 192 class totals | 21/36 strict Sumerian closing heads versus 0/3 strict Iranian heads. | Arithmetic agreement is not enough; comparison set tiny. |
| 193 products / land / Indus | Greek product family tied majority without anchors; Pylos rule missed seven Knossos land attributions; material prediction below majority in 115 Indus field types. | No specific goods, land role or Indus reading can be established. |

These findings argue for a hierarchical prediction task and systematic abstention, not a universal semantic dictionary. They also distinguish reproducible numerical outcomes from interpretation. The [full result index](data/result-index.csv) includes outcomes on other physical comparisons and source reconciliation that are outside this note's main semantic claims.

## 5. Why this could matter

A successful independent-script benchmark would change the starting point for working on unfamiliar writing. Instead of choosing a whole-language affiliation or trying arbitrary phonetic values, researchers could use quantified evidence to prioritize a subset of semantic roles and compare them with independent historical facts. This could help find candidate accounts, tags, names and quantitative fields in very short texts, design more efficient archaeological sampling, identify limits on language-specific versus general conceptual organization and generate falsifiable hypotheses for specialists.

For ancient economic history, one might separate a count from a quantity measured by weight or capacity, distinguish administrative format from product identity, or test whether a label's role tracks a physical container. This can help narrow hypotheses about exchange across regions; it does not establish trade routes, taxes, goods, prices or ownership without independent evidence.

For the Indus corpus, the application would be particularly valuable because the language and readings are unresolved. A prediction such as “this field is probably a quantity” should be tested on withheld object types, sites, repeated designs and independent physical measurements. The evidence must outperform explanations such as grade, series number, arbitrary identity or an emblem. We do not equate a fish-shaped mark with fish, or a sequence of strokes with a known denomination, merely because other civilizations sometimes used such signs.

## 6. The experiment that would turn this into a stronger result

The prospective protocol is in [benchmark.md](benchmark.md). It withholds entire script traditions, starts with comparable broad roles in deciphered Egyptian, cuneiform, Chinese and Mesoamerican writing, excludes source/target shared anchors and label-bearing features, uses separate expert gold labels, groups duplicate artifacts, and compares the source-trained model with shape-only, target-only observable context, carrier, and permutation controls. Ancient scripts differ in how they encode language: compare equivalent tasks where the role really exists; absent categories and undecidable cases must be explicit, not treated as errors. Archaeological-context-only predictive gains do not themselves establish linguistic semantic transfer.

The primary research question is whether a pre-specified cross-tradition model improves precision-recall or balanced performance beyond the best source-free baseline on a genuinely held-out tradition. A second, independent tradition should replicate the direction of improvement. An eventual Indus application comes only after validation on readable traditions; it is a hypothesis generator, not a decipherment claim.

## 7. Conclusion

The development findings suggest a possible hierarchy of transferable information: broad categories can be recoverable in some settings, while exact goods, unit values and personal names often cannot. That is not yet a general law. It is the most useful working hypothesis emerging from the evidence. Our proposed research contribution is to test and measure that boundary under substantially stronger controls, building on established work in graphemic classification, semantic maps and computational decipherment. Success would provide an accountable way to narrow the space of interpretations for unfamiliar symbolic records; failure would still map which sources of context do not generalize.

## References and reproducibility

The [annotated bibliography](sources.md) identifies R1–R11 and further data resources; machine-readable [references.bib](references.bib) is included. The [data README](data/README.md) documents the origin of the metrics, scope of the public extract, graph retrieval SQL, rights restrictions, and limits on reproduction.
