# Offline re-score of m3_before_practice_20261203-171233 with the current scorer (m3_before_practice_relabelled_20261203-175228)

Source `test-data/runs/m3_before_practice_20261203-171233`; questions `test-data/m3_practice.csv` (M3 demo practice set D01-D15, may be tuned on); commit 396b0b72c7; API calls 0.

**Pass: 6/15 (40%) -> 8/15 (53%)**

| Metric | Old | New |
|---|---|---|
| Final action correct | 6/15 (40%) | 8/15 (53%) |
| Key fact found | 0/1 (0%) | 0/1 (0%) |
| Quote verified | 3/6 (50%) | 5/8 (62%) |
| Right document cited | 1/4 (25%) | 1/4 (25%) |
| Valid format (JSON) | 10/10 (100%) | 10/10 (100%) |
| Language matches (Hinglish rows) | 0/1 (0%) | 0/1 (0%) |
| Router office correct | - | n/a |
| Topic 2 action correct (two-action rows) | - | n/a |
| Incomplete: answer shown, key fact missing (lower is better) | - | n/a |
| Needs review: answer shown, expected action not answer (lower is better) | 3/6 (50%) | 1/6 (17%) |

Old "wrong answers shown": D02, D07, D11

## Rows whose scores changed

- D07: action False -> True, quote_verified None -> True, needs_review True -> False; pass False -> True
- D11: action False -> True, quote_verified None -> True, needs_review True -> False; pass False -> True

## Rows for a human to read

- Incomplete (answer shown, key fact missing): none
- Needs review (answer shown, expected action not answer): D02 (expected clarify): "A student must maintain a minimum attendance of 70% in a course during a semester, cons..."
