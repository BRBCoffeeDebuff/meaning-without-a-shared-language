# Akkadian cuneiform corpus

We sampled the [State Archives of Assyria Online](https://oracc.museum.upenn.edu/saao/corpus) through the [Akkademia archive](https://github.com/gaigutherz/Akkademia/tree/4684b30d95cfc02c22ec2b4d006ba65d2bbd6996/raw_data/saao) at commit `4684b30d95cfc02c22ec2b4d006ba65d2bbd6996`. Each nonempty source JSON carries its own CC0 notice and a 2019 timestamp. Credit goes to the SAA volume editors, the State Archives of Assyria Online team, ORACC and the Akkademia project. See [Gordin et al. (2020)](https://doi.org/10.1371/journal.pone.0240511), the [ORACC Grapheme Description Language](https://oracc.museum.upenn.edu/ns/gdl/1.0/) and the [Akkadian stylesheet](https://oracc.museum.upenn.edu/doc/help/languages/akkadian/akkadianstylesheet/).

## Replication

Run `python cuneiform.py --output cuneiform --n 400` with Python 3.12 and an internet connection. To reuse a saved sample, pass `--manifest cuneiform/manifest.tsv`. The script checks each raw file's pinned Git blob hash, text ID and source license. To avoid resampling, keep the complete list of candidate paths, including empty entries.

## Split and unit of analysis

The sample frame consists of 5,015 unique P-number paths under numbered SAA volumes in the pinned tree. Sort on SHA-256 of the literal string `AKK2026` concatenated with the P-number and select the first 400 entries. Zero-based even positions supply context. Odd positions independently supply role annotations. Two empty files retain their positions but provide no observations. Exclude empty sign streams and later occurrences of exact duplicate streams across both panels. A P-number identifies a published text. Formulaic parallels or multiple editions of related material may remain.

The context table records the count of every eligible Unicode cuneiform codepoint per P-number. Restrict to Akkadian words in the ORACC JSON. Exclude graphemes marked broken or queried and skip glosses. Retain the basic U+12000 to U+123FF inventory, including components of encoded sequences and determinatives when present. The model should see anonymous counts and co-occurrences. Neither reading, case, word boundary, nor the gold-panel annotation frequencies should enter its features.

In the label panel, assign a logographic use when a single codepoint outside a determinative carries the explicit ORACC `role=logo` tag. Infer a syllabic use from an otherwise unmarked lowercase `v` reading in Akkadian. The latter is an editorial proxy. Exclude multi-codepoint readings, numerals recorded only as numbers, determinatives, and ambiguous tags from role evidence. Require at least five such uses in at least two annotation texts, at least 90% agreement on the role, and presence in the separate context sample. The pure-label sensitivity requires 100% agreement. Roles 0 and 1 mean principally syllabic and principally logographic respectively. These labels describe observed use among eligible tokens. They do not establish that a sign has only one function.

The script also checks label consistency on the incidence panel after assignment. For this audit only, consider signs with at least five eligible uses there and an unambiguous majority. These observations never alter training labels or inclusion. The archive contains normalized editorial sign identities. Cuneiform allographs, segmentation, genre balance, and ambiguities in sign annotation can affect comparisons across writing traditions. A constituent of a multi-sign logogram may receive logographic evidence, even when it does not represent a complete word by itself.

## Sample audit

Of 400 candidate paths, 398 were nonempty. The context panel contains 24,489 preserved glyph tokens from 200 texts, 289 codepoint types, and 8,772 sign–text pairs. The 197 usable annotation texts supply 17,539 eligible uses. The matched sample contains 75 mostly syllabic and 43 mostly logographic signs. Requiring 100% agreement retains 36 of each. Separately checking the context-panel majority yielded 115 matches among 116 assessable signs for the primary labels and 69 of 70 for the stricter labels. This is an annotation consistency check, unrelated to predictive accuracy.

## Occurrence-level experiment

After preparing the sample run `python export_occakk.py --input cuneiform`. The separate occurrence experiment pools both panels. It assigns the position of each retained codepoint from zero in the ORACC edition's GDL order. Word and line boundaries are discarded. Filtering damaged or absent graphemes can bring originally separated signs next to one another. Editorial ordering of ligatures and sign groups can differ from spatial arrangement on a tablet.

Across 397 distinct retained streams, 46,167 tokens represent 301 Unicode sign types. The occurrence table retains 9,057 unlabeled positions for context. Among 37,110 scored observations, 27,168 are syllabic proxies and 9,942 have logographic tags. A total of 176 signs occur in both roles and account for 33,170 labeled uses. The separate sign-type labels are unnecessary for this experiment. A test of alternatives for a single sign should compare its own uses and account for shared documents, since pooling all tokens can reward recognition of common signs.
