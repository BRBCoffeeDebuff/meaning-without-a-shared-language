# External Akkadian corpus check

The [Royal Inscriptions of the Neo-Assyrian Period](https://oracc.museum.upenn.edu/rinap/) supply a different collection and genre within Akkadian. Data come from the [Akkademia archive of RINAP volumes 1 through 5](https://github.com/gaigutherz/Akkademia/tree/4684b30d95cfc02c22ec2b4d006ba65d2bbd6996/raw_data/rinap). The script requires the archived JSON to carry a CC0 declaration, verifies each Git blob and Q-number, and records the exact files in the manifest. This description concerns the archived JSON. Other editions, translations, or images can have different terms. Credit belongs to the RINAP volume editors, the RINAP project, ORACC, and the Akkademia team.

The sample frame is 827 distinct Q-number files. The first 400 entries in ascending SHA-256 order of the literal string `AKK2026` followed by the Q-number were selected before evaluation. The [ORACC Q-catalogue](https://oracc.museum.upenn.edu/qcat/qcat-doco.html) and [composite text guidance](https://oracc.museum.upenn.edu/doc/help/editinginatf/composites/index.html) explain why each Q-number here counts an edited composition. A single composition can incorporate multiple physical witnesses.

The standalone script retains the original SAA extraction functions. It processes Akkadian words in GDL order, drops graphemes marked broken or queried, omits glosses, and keeps U+12000 through U+123FF. A single codepoint outside a determinative receives a positive label for the explicit `role=logo` annotation, or a negative label for a lowercase unmarked reading in the `v` field other than `x`. The negative label is a proxy for syllabic use. Multi-codepoint constituents, determinatives, and other unresolved cases stay in the context with blank roles. Word and line boundaries are omitted, so adjacent retained positions may span gaps. The [ORACC Grapheme Description Language](https://oracc.museum.upenn.edu/ns/gdl/1.0/) documents role annotations.

Only the first nonempty occurrence of each exact codepoint sequence survives across the original SAA panel, both SAA replication panels, and this collection. The comparison ignores role labels and checks every retained SAA text ID against each candidate Q-number. Similar phrasing and near-duplicates may remain, and edition length can vary widely. The result tests whether a pattern persists across corpora within a shared script and editorial framework. It cannot independently establish transfer across language families or over separate transcription conventions.

After producing the three SAA directories with the original scripts, run the following.

```sh
python royal_akkadian.py --saa cuneiform replication replication2 --output royal
```

Supply `--manifest royal/manifest.tsv` to rerun the frozen sample without a GitHub tree lookup. Each SAA directory must contain its original `occakk.tsv`. The output files report all candidate paths, exclusion reasons, observed sequences, and checksums.

## Audit

Of the 400 sampled compositions, 30 yielded no signs under the existing extraction rules. One repeated an earlier royal stream. No stream matched a prior SAA text. The remaining 369 editions contain 187,375 retained signs, with 157,464 labeled uses spread across 368 editions. Of those uses, 131,194 carry the syllabic proxy and 26,270 have explicit logographic tags. Among 318 observed sign types, 219 occur in both roles.

The median edition contributes 54 sign tokens. The longest contributes 17,280 and the ten longest contribute 88,139 in total, including 74,274 labeled uses. Pooled results can therefore depend disproportionately on a few long narratives. Consider equal weighting across documents and sensitivity to excluding the longest texts.
