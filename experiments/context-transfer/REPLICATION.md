# Additional Akkadian occurrence panels

The 400 original [State Archives of Assyria Online](https://oracc.museum.upenn.edu/saao/corpus) candidate texts occupy positions 0–399 in the previously defined hash order. Replication panel A takes positions 400–799. Panel B takes positions 800–1199. Every index is zero-based. The data come from the same [Akkademia snapshot](https://github.com/gaigutherz/Akkademia/tree/4684b30d95cfc02c22ec2b4d006ba65d2bbd6996/raw_data/saao). They test generalization to fresh tablet editions within that collection. Repeated formulae, scribal conventions, editorial practices, and genre distributions can persist across panels.

Reproduce the original `cuneiform` directory with `cuneiform.py` and `export_occakk.py`, then run the following with `cuneiform.py` on the Python import path.

```sh
python replicate_akkadian.py --first cuneiform --output replication
python replicate_akkadian.py --first cuneiform --previous replication --output replication2
```

A panel-specific `--manifest path/to/manifest.tsv` skips tree enumeration and reuses that sample's Git blob hashes. The script checks every nonempty downloaded text against its blob hash, P-number and explicit CC0 release statement. The original word and sign parsers are reused unchanged. For each panel, every candidate P-number is distinct across all panels. The first instance of each nonempty codepoint sequence survives. Sequence comparisons ignore role labels. Exact repeats within the new panel and across all prior panels are excluded. The `excluded.tsv` output records all exclusions and identifies duplicate matches when applicable.

The `occakk.tsv` table reports P-number, zero-based position within the filtered edition, Unicode sign ID, and an optional role label. Labels 0 and 1 represent the original syllabic proxy and explicit logographic annotation respectively. Each `occakk_summary.json` records coverage and checksums. Identical filtered streams are removed across panels, but near-duplicates can remain. Common genre features may recur across many documents.
