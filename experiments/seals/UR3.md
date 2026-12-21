# Independent Ur III administrative tablet extraction

Source attribution goes to the [Cuneiform Digital Library Initiative](https://cdli.earth), its contributors, editors and catalogers. Source files come from the [August 2022 bulk data release](https://github.com/cdli-gh/data/tree/d66b12b065af39a57d640576b4c7e098db5dac7f). The extraction uses the catalog and the unblocked ATF transliterations at the same revision. Each is verified against the SHA-256 digest in its Git LFS pointer. Check [CDLI's terms of use](https://cdli.earth/terms-of-use) for reuse. CDLI requests attribution for substantial reuse of text and specifies separate treatment for images. No images were used. The repository containing that snapshot does not specify a blanket open license for those files.

From a directory containing `extract_ur3.py` and the Study 195 document list, run the following. The script uses Python's standard library and fetches about 242 MB of input data if uncached.

```sh
python extract_ur3.py --raw raw --exclude exclude195.txt --output .
```

Study 195 supplies 1,962 source document IDs including 1,422 CDLI P numbers. All P numbers matched this catalog. Those records supply 263 distinct base seal identifiers after conservative grouping of numeric variants. The remaining 540 source IDs belong to other traditions. The output retains audit rows for overlap, with a separate eligibility flag. Original artifact pages can be reached using the pattern `https://cdli.earth/artifacts/100007` for P100007.

## Sample and limitations

The exact period and genre fields identify 106,802 Ur III administrative records. Of these, 24,298 distinct CDLI P numbers have an explicit seal section. Numbered tablet lines and seal legend lines are extracted separately. Numbered lines inside an envelope are discarded. Thus an envelope-only entry cannot contribute a tablet body. The document table contains all 24,298 rows, including nine P numbers with repeated ATF records. Their first matching record is retained for audit only.

Eligibility requires a catalog object of tablet or tablet and envelope, a single tablet section, a nonempty numbered body and legend, one unambiguous numeric S-number optionally followed by a decimal variant, no multiple seal annotation, and a unique ATF record. All P numbers and base seal IDs associated with Study 195 are excluded. For instance, the exclusion of S003673 also excludes S003673.3. This grouping is conservative. An S-number root does not guarantee one physical die, one unique owner, or one independently identified business. Identical legend text can occur under distinct catalog IDs.

The remaining 12,691 candidate records span 4,180 seal roots. Of those, 1,262 occur more than once. Umma accounts for 7,778 records, followed by Girsu with 1,786 and Puzriš-Dagan with 975. A stricter test should account for these skews and consider site, period, and publication effects. The primary catalog date can be partial, uncertain, or inferred from the same text. Among 11,470 rows with two nonempty parsed ruler and year fields, one has an unknown ruler marker. Across 7,329 rows the month field is populated, without implying that every date is independently verified.

These rows include 12,683 unique raw body strings. Compared with all administrative records that have seal sections and are in Study 195, zero eligible rows have an identical body, while 21 records from eight eligible roots share seven identical legend strings. Compared with the broader 8,232 rows touching any prior seal root, 109 eligible records from 28 roots have a matching legend and two records have a matching body. A strict sensitivity analysis should remove repeated bodies and matching legends, ideally at root level. Near-duplicates and abbreviated formulae can remain.

## Table schema

Use a CSV reader with tabs as delimiters and ordinary double-quote escaping. Decode `body` and `legend` with `json.loads`. Both lists preserve the order of numbered lines, original transliteration, brackets and uncertainty markers, without line numbers. Unit identifiers and provenance should stay separate from sign-only features. The extraction contains no commodity classifications.

| Fields | Meaning |
|---|---|
| `doc`, `seal_id`, `seal_root` | CDLI P number, original S-number field after trimming spaces, and sole identified numerical S-number without any suffix |
| `site` | Original catalog provenience, preserving uncertainty and modern toponyms |
| `reign`, `year`, `month`, `day` | Four-part catalog date when strictly parseable. A field of 00 becomes empty. Handle the additional placeholder -- as unknown |
| `date_of_origin`, `alternative_years`, `dates_referenced`, `date_remarks`, `accounting_period` | Original catalog date fields |
| `publication`, `designation`, `publication_date` | Catalog primary publication, designation and date of publication |
| `series`, `volume`, `prefix` | Heuristic series, volume and leading citation token derived from publication, falling back to designation for unpublished entries. These can require normalization |
| `body`, `legend` | Distinct JSON arrays of ATF lines in tablet and seal sections |
| `prior_doc`, `prior_root` | Binary indicators for excluded Study 195 P number and any associated base seal ID |
| `multi`, `eligible`, `exclusions` | Binary multiple-seal flag, binary eligibility, and pipe-separated reasons for exclusion |
| `object_type`, `seal_sections`, `tablet_sections`, `envelope_sections`, `atf_records` | Object type and source record counters |
| `subgenre`, `museum_no`, `collection`, `seal_information` | Additional unmodified catalog metadata |
