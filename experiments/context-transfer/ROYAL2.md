# Second panel of RINAP royal inscriptions

This panel exhausts the remaining 427 [RINAP editions in the pinned Akkademia corpus](https://github.com/gaigutherz/Akkademia/tree/4684b30d95cfc02c22ec2b4d006ba65d2bbd6996/raw_data/rinap). It uses positions 400–826, inclusive, in the original zero-based SHA-256 order of `AKK2026` plus the Q-number. The first 400 candidates are excluded, including documents that yielded no eligible signs. The [ORACC Q-catalogue](https://oracc.museum.upenn.edu/qcat/qcat-doco.html) describes the composite text identifiers. A Q-number identifies an edition of a composition and can represent several witnesses.

After generating the three SAA panels and the original royal panel, run this command with the updated standalone script.

```sh
python royal_akkadian.py --prior cuneiform replication replication2 royal --start 400 --count 427 --output royal2
```

Use `--manifest royal2/manifest.tsv` to replay the fixed panel without re-querying the source tree. Keep the first royal panel's `manifest.tsv` and all four previous `occakk.tsv` files. The script validates source identifiers, Git blob hashes, archived JSON CC0 declarations, the combined order of both royal manifests, and all previously retained codepoint streams. Exact duplicate streams ignore roles. The sign parser and eligibility rules are unchanged. Logographic annotations are explicit. Syllabic use is inferred from unmarked lowercase values. No per-document minimum length is imposed at extraction.

This panel has new compositions from the same archive, genre, writing tradition, and annotation conventions. It shares recurring formulae and can include near-duplicates. A few lengthy narratives may dominate pooled token results. Close parallels, editorial normalization, and adjacency across filtered gaps can produce dependencies even when complete sign sequences differ. It therefore checks reproducibility on further material from this corpus. Interpretation as an independent new writing tradition would be unwarranted.

## Sample audit

Among 427 candidate compositions, 37 supplied no retained signs. Three complete filtered streams matched an earlier RINAP composition, five matched another composition in this panel, and none matched the SAA samples. The resulting 382 distinct texts contain 132,963 tokens and 324 sign types. Across 380 texts with role observations, 91,228 uses carry the syllabic proxy and 20,429 have explicit logographic tags. The remaining 21,306 positions carry no role. The 214 sign types observed in both roles account for 106,920 labeled tokens.

The median text length was 58.5 tokens. The ten longest texts together contain 57,233 tokens and 48,198 labeled uses. Across both royal panels, all 827 Q-numbers were accounted for, with 751 distinct retained texts and 269,121 labeled occurrences. Across the three SAA and two RINAP panels, all 1,943 retained IDs and sign streams were distinct.
