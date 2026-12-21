# Literature foundation and source ledger

Reviewed 20 December 2026. This is a targeted scoping bibliography, not a systematic review or a priority claim. Each entry distinguishes what the work establishes and what it does not establish for our question. Links resolve to publication pages, DOI, or author-hosted full papers. Cite original researchers and editions rather than our summary. 

## R1 — Regier, Terry; Khetarpal, Naveen; Majid, Asifa (2011)

[Inferring Conceptual Structure from Cross-Language Data](https://terry-regier.github.io/lclab/papers/semantic-maps-cogsci-conf-2011.pdf). *Proceedings of the 33rd Annual Meeting of the Cognitive Science Society*.

**Relevance:** Conceptual graphs induced from cross-language data; new-language categories can fit the inferred network. Not anonymous glyph inference.

## R2 — Xu, Yang; Duong, Khang; Malt, Barbara C.; Jiang, Serena; Srinivasan, Mahesh (2020)

[Conceptual relations predict colexification across languages](https://doi.org/10.1016/j.cognition.2020.104280). *Cognition 201, 104280*.

**Relevance:** Conceptual associations predict colexification across about 250 languages. Known lexical meanings, not undeciphered scripts.

## R3 — Kiela, Douwe; Vulić, Ivan; Clark, Stephen (2015)

[Visual Bilingual Lexicon Induction with Transferred ConvNet Features](https://aclanthology.org/D15-1015/). *EMNLP 2015, pp. 148–158*.

**Relevance:** Visual grounding helps induce lexical correspondences from labeled images. Source and target referents are accessible via words/images.

## R4 — Goldwasser, Orly; Handel, Zev (2024)

[Introduction: Graphemic classifiers in complex script systems](https://doi.org/10.1177/25138502241234025). *Journal of Chinese Writing Systems 8(1), 2–13*.

**Relevance:** Closest comparative foundation: classifiers in Egyptian, Chinese and Sumerian and the iClassifier program. Does not by itself establish blind target-tradition prediction.

## R5 — Xú, Yanru; Goldwasser, Orly (2024)

[The Semiotic Functions of Semantic Classifiers in Ancient Egyptian Scripts and Ancient Chinese Scripts: A Comparative Essay (With Some Remarks on Semantic-Semantic Compounds–Huìyì)](https://cris.huji.ac.il/en/publications/the-semiotic-functions-of-semantic-classifiers-in-ancient-egyptia/). *Hieroglyphs 2*.

**Relevance:** Especially relevant comparison of independent traditions. Bibliographic record and Xu's Cambridge research description checked; full article not retrieved. Do not infer its detailed results or novelty limits from metadata alone.

## R6 — Nikolaev, Dmitry; Grotenhuis, Jorke; Harel, Haleli; Goldwasser, Orly (2024)

[Classifier identification in Ancient Egyptian as a low-resource sequence-labelling task](https://aclanthology.org/2024.ml4al-1.5/). *Proceedings of ML4AL 2024, pp. 42–47*.

**Relevance:** Full paper: supervised sequence labeling of Egyptian classifiers; out-of-domain loss; finer function labeling left as future work. Benchmark precedent, not equivalent independent-target semantic task.

## R7 — Luo, Fuwen; Wan, Zihao; Wang, Ziyue; Liu, Yaluo; Xu, Pau Tong Lin; Qiao, Xuanjia; Wang, Xiaolong; Li, Peng; Liu, Yang (2026)

[Enabling Stroke-Level Structural Analysis of Hieroglyphic Scripts without Language-Specific Priors](https://aclanthology.org/2026.findings-acl.1383/). *Findings of ACL 2026, pp. 27794–27810*.

**Relevance:** HieroSA transfers stroke-level representations; semantic-retrieval candidates are drawn within each script (PDF Appendix I.2). A close computational precedent and feature extractor to evaluate.

## R8 — Luo, Jiaming; Hartmann, Frederik; Santus, Enrico; Barzilay, Regina; Cao, Yuan (2021)

[Deciphering Undersegmented Ancient Scripts Using Phonetic Prior](https://aclanthology.org/2021.tacl-1.5/). *Transactions of the Association for Computational Linguistics 9*.

**Relevance:** Models phonetic evolution and cognate alignments, tests Gothic, Ugaritic and Iberian. Complementary to meaning category ranking without phonetic correspondences.

## R9 — Rao, Rajesh P. N.; Yadav, Nisha; Vahia, Mayank N.; Joglekar, Hrishikesh; Adhikari, R.; Mahadevan, Iravatham (2009)

[Entropic evidence for linguistic structure in the Indus script](https://doi.org/10.1126/science.1170391). *Science 324(5931), 1165*.

**Relevance:** Sequence patterns offered as evidence of linguistic structure. Not a semantic translation.

## R10 — Sproat, Richard (2014)

[A Statistical Comparison of Written Language and Nonlinguistic Symbol Systems](https://doi.org/10.1353/lan.2014.0031). *Language 90(2)*.

**Relevance:** Contrasting/nonlinguistic interpretation; requires comparison to nonlinguistic symbol systems and robust baselines.

## R11 — Mukhopadhyay, Bahata Ansumali (2019)

[Interrogating Indus inscriptions to unravel their mechanisms of meaning conveyance](https://doi.org/10.1057/s41599-019-0274-1). *Palgrave Communications 5, article 73*.

**Relevance:** Indus-specific structural and semantic interpretation, including hypothesis of formal administrative data-carriers. Direct precedent for category/context hypotheses.

## Corpus and implementation resources (not claimed as new research)

- [iClassifier / ArchaeoMind](https://www.archaeomind.net/): annotation and comparative classifier networks, as described in R4 and R6.
- [Yanru Xu, Cambridge research profile](https://www.emma.cam.ac.uk/people/yanru-xu): ongoing comparative Egyptian/Chinese pictographic and classifier research (research description, not a paper).
- [HieroSA code](https://github.com/THUNLP-MT/HieroSA): source for assessing stroke-level representation.
- [Thesaurus Linguae Aegyptiae](https://thesaurus-linguae-aegyptiae.de/): Egyptian annotated corpora; inspect release and terms.
- [Akkadian RIAO treebank](https://github.com/UniversalDependencies/UD_Akkadian-RIAO) and [CDLI Ur III corpus](https://github.com/cdli-gh/mtaac_cdli_ur3_corpus): readable cuneiform controls; never treat two languages in shared cuneiform as independent traditions.
- [eDiAna Luwian corpus](https://www.ediana-remake.gwi.uni-muenchen.de/corpus): hieroglyphic Luwian examples.
- [LiBER](https://liber.cnr.it/): Linear B resources.
- [Maya Hieroglyphic Text and Image Archive, University of Bonn](https://digitale-sammlungen.ulb.uni-bonn.de/maya): candidate independent tradition, ongoing annotation and image archive, check item-specific terms and gold-label uncertainty.
- [Visual Lexicon of Aztec Hieroglyphs](https://aztecglyphs.wired-humanities.org/): candidate Nahuatl comparative corpus; separate script, genre, date, and loan/contact controls.
- [Original study 160 source index](data/study160-source-index.csv): source locators recorded by the research graph, including pinned corpus revisions and specimen references. These locators are provenance, not an independent validation of every underlying source.
- [Original Indus workflow](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow): prior project. This release is not a mirror of the source database or its raw artifacts.

## Search scope and remaining literature work

Targeted searches covered ancient Egyptian/Chinese/Sumerian graphemic classifiers, comparative cognitive semantics, cross-linguistic conceptual maps, visual bilingual lexicon induction, ancient script stroke-level representation, computational decipherment with phonetic priors, and Indus statistical/semantic analyses. Search for additional work in historical linguistics, semiotics, script typology, sign-language iconicity and language-independent numerical notation. Review the entire relevant journal issues and Xu's dissertation, verify full texts and citation chains, run backward and forward citation searches, and record inclusion criteria and dates. A claim of priority must survive that process and independent expert review. Do not confuse a failure to find a paper with evidence that it does not exist.
