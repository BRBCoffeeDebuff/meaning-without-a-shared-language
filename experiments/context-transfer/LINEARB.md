# Linear B source and parsing audit

The [InsiderPhD tablet export](https://github.com/InsiderPhD/Linear-B-Dataset/blob/50099082190f2b0b98ad5e15fc35cfed51161587/tablet-sets/tablets.csv) contains a cleaned transcription and a longer original transcription. We use only the latter to retain commodity signs. The repository identifies the underlying files as Deaditerranean transliterations. This convenience corpus has duplicate entries, editorial interventions and uncertain coverage. [DĀMOS](https://damos.hf.uio.no/about/texts/) documents the extent of revisions and joins in published Mycenaean editions. This sample should be validated against a current critical edition before any philological interpretation.

For each numbered edition identifier we keep one transcription. We exclude conflicting versions, collisions of site and first tablet number, likely insertions of modern commentary, and rows with no recognized signs. The filter conservatively discards some distinct tablets. Additional joins, duplicated designs and residual editorial material remain possible. Parentheses indicating uncertain readings are retained. Compound signs can contribute recognized components. Numeric quantities, unknown tokens and abbreviated adjuncts outside a restricted mapping are ignored. Inventory signs with no role label can still supply contextual information.

The [Unicode Linear B standard](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-8/) and [Diccionario micénico index](https://www.cervantesvirtual.com/bib/portal/diccionariomicenico/contenido/listalog.html) guide the mapping from transliterations and inventory numbers to sign identity. Role 0 means Unicode syllable and role 1 means Unicode ideogram, including vessel signs. Seven syllables explicitly cross-referenced to ideograms in the [Unicode names list](https://www.unicode.org/charts/nameslist/n_10000.html) are excluded from gold. Some retained signs may have other roles in context. These are inventory labels. They cannot establish the use of a particular sign occurrence. Latin case and word spelling participate in parsing, so the data reflect expert editing. Only the incidence matrix should feed context features. Site, editorial series, transliteration, sign IDs and numerical codepoint order should never be model inputs.

## Coverage

The 7,370 rows contain 4,794 distinct identifiers. We omit 14 without numbers, 27 with conflicting or colliding identifiers, 34 with possible commentary, and 268 without mapped signs. The result has 4,451 units and 30,584 distinct unit/sign pairs containing 45,967 parsed tokens from 200 sign types. Of these, 67 have syllable labels and 113 have ideogram labels. At five or more units per sign, the counts fall to 66 and 43. This large change warrants a frequency control. The inventory contains 3,111 Knossos and 1,023 Pylos units, plus 317 from four smaller collections. Text genre, unequal survival and rarity of specialized administrative signs may explain part of the differences.

## Reproduction

Run `python prepare_linearb.py /path/to/output`, or supply `--source /path/to/tablets.csv` to use a local copy. The source was obtained via GitHub's file service. Both the Git blob and SHA-256 matched, and repeated local parses gave identical files. The direct download path is provided for other environments. No raw transcription is included.

| File | SHA-256 |
|---|---|
| tablets.csv | `0a1e6acaabf73b8232fab89e95fc64024202027f4681f20cf71d2084cd2da0ea` |
| incidence.tsv | `15f10ed17c2d6b5923c4d91c0a326d1c25b4456173c34a035f15572b31dadcff` |
| roles.tsv | `8881a8c7c065bfd88f5497a2d6958e0c8c3486d7e43a2e2fe67820dab12630fc` |
