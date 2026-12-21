# Data and provenance

**Snapshot:** 2026-12-20, original Indus research graph, research branch. This release is an aggregate, read-only extraction. It is not a complete graph dump, corpus, or a replication of the models. No database endpoint, credentials, raw inscriptions, images, copyrighted full texts or private storage objects are included. No rights are granted over external data.

| File | Content |
| --- | --- |
| studies-160-193.csv | 34 study metadata records, title, date, method, original research-branch path |
| result-index.csv | 184 test-result summaries linked by graph edges; report titles verbatim as original project results, including negative results; no new validation |
| study160-161-selected-metrics.json | Original graph numeric records for three Study 160 and two Study 161 nodes, including context negatives and all restoration subgroups |
| study193-transfer.csv | 36 aggregate measurement transfer observations, including methods and scores recorded by graph; no individual token data |
| table-manifest.csv | 44 original table path/row count/hash references for studies 160 and 193; hashes refer to the original tables, NOT the files here |
| study160-source-index.csv | 22 original source locators, including edition/revision and specific evidence locations |

The research graph's node labels use internal result IDs that serve as stable provenance references. Study numbers are not chronological independent experiments; tasks within each may overlap. Method labels in data (weight, landscape, family, unshared, profile, etc.) are inherited from source. “n” counts as reported; varying rows and weighting mean it is not always an independent artifact count. Graph descriptions are not independent expert annotations. Use paper.md for interpretation and limitations.

## Read-only retrieval queries

The following queries document the extraction, for authorized holders of the original graph. They do not provide public database access. No database connection is needed to run the included summary script on the public extract.

```sql
SELECT id, properties FROM kg.nodes
WHERE kind = 'published_study' AND id ~ '^kg:study:(16[0-9]|17[0-9]|18[0-9]|19[0-3])$'
ORDER BY id;

SELECT e.src AS study, e.dst AS id, n.properties
FROM kg.edges e JOIN kg.nodes n ON n.id=e.dst
WHERE e.src ~ '^kg:study:(16[0-9]|17[0-9]|18[0-9]|19[0-3])$'
  AND n.kind='test_result'
ORDER BY e.src,e.dst;

SELECT id, kind, properties FROM kg.nodes
WHERE properties->>'study'='kg:study:193' AND kind='source_observation'
  AND (id ILIKE '%transfer%' OR properties->>'dataset'='transfer')
ORDER BY id;

SELECT id, kind, properties FROM kg.nodes
WHERE properties->>'study' IN ('kg:study:160','kg:study:193')
  AND kind IN ('published_table','published_reference')
ORDER BY id;
```

The published extract selects columns rather than dumping all properties. Study 160 metrics are transcribed from the selected JSON test result nodes; Study 193 maps aggregate rows without change to counts or scores. The original path names describe the research branch and may not yet exist on the original GitHub default branch. Their original table hashes enable future artifact matching; no assertion that a table file was downloaded or verified against the hash.

## Summary arithmetic only

Run `python3 scripts/summarize.py` from repository root. The script verifies the data shape and prints AP scores, differences versus baselines, and Study 193 hit fractions. It checks the reported numbers as extracted, not the scientific validity of their computation. Independent model reproduction will require the exact source code, eligible input features, raw or licensed corpora, preprocessing, split/label manifests, and predictions. Request these from the original research project before treating the findings as confirmatory. 
