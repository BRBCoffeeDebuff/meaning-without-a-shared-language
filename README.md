# Meaning Without a Shared Language
## Cross-writing-tradition semantic inference

**Can we learn what an unknown written sign is doing, without knowing how it was spoken?**

Imagine a label on an ancient container. Even if we cannot read the language, we might infer that one part of the label describes a quantity and another identifies a place. We cannot thereby tell whether the place is a port, a farm or a city, nor can we pronounce its name. That difference is the central research question.

We investigate whether functional and broad conceptual information can transfer between ancient writing traditions with no established shared linguistic ancestry, using sign structure, context and independent knowledge of the objects on which inscriptions appear. This builds on comparative classifier research, cross-language semantic maps, visual lexical induction and computational decipherment. It is not a claim that ancient scripts share a language or that the Indus script has been deciphered.

**Version 0.3 · 20 December 2026 · Exploratory research, not peer-reviewed**

### New archaeological results

- [What does a repeated seal tell us about a record?](experiments/seals/README.md) Earlier documents linked to the same seal helped predict administrative wording at Drehem when the recorded item changed. A second sample repeated the difference from Umma. Archive composition and the treatment of mixed cargo limit interpretation.
- [Can placement predict the class of a Persepolis tablet?](experiments/seals/PERSEPOLIS.md) The simple rule using surfaces missed the benchmark once shared devices were withheld.
- [When do three tall strokes recur in Indus inscriptions?](experiments/indus-strokes/README.md) A known sign sequence yields a testable restoration rule. We document edge exceptions, the limits of each control and five objects for photographic review.

### Earlier cross-script tests

[What can the neighbors of a sign tell us?](experiments/context-transfer/README.md) reports the transfer tests. The Egyptian-trained model fell short of simple frequency in Maya and Linear B. Within Akkadian, a model trained on one archive ranked word versus sound uses of the same sign at 58.7% concordance on fresh royal inscriptions. A tie gives 50%. The model had no labeled training examples of the sign being judged. No specific word or Indus reading follows from this result.

- [Plain-language research paper](paper.md)
- [Literature and annotated bibliography](sources.md) · [BibTeX](references.bib)
- [Prospective benchmark protocol](benchmark.md)
- [New: independent-script geometry pilot and within-Maya context test](experiments/geometry-pilot/README.md) — actual held-out tests, including negative and inconclusive results
- [Data, provenance, and reproducibility limitations](data/README.md)
- [All 184 linked test-result summaries from studies 160–193](data/result-index.csv)
- [Measurement transfer: 36 aggregate rows](data/study193-transfer.csv)
- [Reproduce the published summary calculations](scripts/summarize.py)

### What we currently learned

| Development observation | Meaning |
| --- | --- |
| In Study 160 a hill/landscape cue improved geographic-name ranking in several readable corpora, including Egyptian when trained on Sumerian. | Broad conceptual categories could help prioritize candidates; the hand-defined family and annotation pipeline may carry semantic information. |
| Study 193's unshared-method Greek subset: 11/13 measurement dimensions correct versus 7/13 majority; product family 4/13, tied with majority. | Broad categories were easier than fine categories in this screen; small, selected and retrospective. |
| Study 161 failed every cross-script role-ranking gate; Study 173's unit-choice score was chance-level. | Transfer is selective, not universal. |
| Study 178 recovered 50/57 overt epithets but 0/57 names. | Relational functions may be more recoverable than arbitrary lexical labels; this bilingual task is not independent cross-script validation. |

The development evidence motivates, but does not establish, the proposed capability. See the paper for alternative explanations and the full index for negative results.

### Contributing

We welcome critical replication, philological review, corrections to the bibliography, and clearly licensed benchmark data. Keep glyph depictions, observed features, expert labels, and archaeological interpretations separate. Do not upload restricted corpus text or images; record exact dataset release and terms. Do not present speculative readings as established meanings.

This project follows the earlier [Indus research workflow](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow). Please cite specific versions of both projects and primary corpus authors. No blanket open license is asserted over third-party data; rights and licensing decisions for future releases must be documented first.
