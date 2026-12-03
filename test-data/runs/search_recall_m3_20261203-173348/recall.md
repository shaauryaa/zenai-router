# Search recall: routed5_all3_prog (old, M2 final) vs routed_fill8 (new) (search_recall_m3_20261203-173348)

Search query and domain: P1 v2's topics as saved in `test-data/runs/final_20261124-181511`, `test-data/runs/fresh_20261124-183516`, `test-data/runs/m3_before_practice_20261203-171233` (no API call). Rows with an expected_page, one per part. k = 8. Metric definitions: docstring of `code/helpdesk/search_recall.py`.

Old search reproduces the saved retrieval: yes, every part that searched.

| Set | Rows | Page hit@8 old | Page hit@8 new | Doc hit@8 old | Doc hit@8 new | Fact hit@8 old | Fact hit@8 new |
|---|---|---|---|---|---|---|---|
| seen | 16 | 13/16 (81%) | 13/16 (81%) | 16/16 (100%) | 16/16 (100%) | 13/16 (81%) | 13/16 (81%) |
| fresh2 | 15 | 14/15 (93%) | 14/15 (93%) | 14/15 (93%) | 14/15 (93%) | 13/15 (87%) | 13/15 (87%) |
| practice | 3 | 0/3 (0%) | 2/3 (67%) | 2/3 (67%) | 3/3 (100%) | 0/1 (0%) | 1/1 (100%) |

## Rows whose result changed

| Row | Domain | Sections old -> new | Page old -> new | Doc old -> new | Fact old -> new |
|---|---|---|---|---|---|
| D03 | CAMPUS_SERVICES | 4 -> 8 | miss -> hit | miss -> hit | miss -> hit |
| D04 | CAMPUS_SERVICES | 4 -> 8 | miss -> hit | hit -> hit | n/a -> n/a |

Rows that lose a hit: none.
