# Milestone 3 evaluation: Baseline (M1) vs Final (M3)

Sources: blind scores `review/m3_blind/scores.csv`; A/B key `review/m3_blind/key.csv` (kept out of git); labels `test-data/m3_eval.csv`;
runs `test-data/runs/m3_before_baseline_20261203-170920` (Baseline), `test-data/runs/m3_after_final_20261204-003852` (Final),
`test-data/runs/m3_before_m2final_20261203-171018` (M2, automatic check only).

## a) How it was done

1. 12 held-out questions (E01-E12) written by the team; none was used for tuning any prompt or search setting.
2. Both versions used the same model and settings: gemini-3.5-flash-lite, temperature 0, no fallback model.
3. Baseline = the M1 prompt + plain BM25 top-5 over the whole knowledge base. Final = the frozen M3 pipeline (tag `m3-final`: P1 v3.2 router, routed_fill8 search, P2 v2, quote check v2, P3 v2).
4. For each question the two outputs were shuffled into A and B and scored blind by a team member on 3 criteria, 0-10 each: Correct (C), Source (S), Behaviour (B).
5. The A/B key was revealed only after all scores were filled in. Winner per row = higher total C+S+B; equal totals = tie.

## b) Results per question

| ID | Question (short) | Type | Baseline C/S/B | Final C/S/B | Winner | Note |
|---|---|---|---|---|---|---|
| E01 | Father retired Army officer: any scholarship? | normal | 5/5/10 | 10/5/10 | Final | Baseline names the scholarship but omits the 5% and gives a section, not a page; Final has the right page, but neither quote contains the 5% wording |
| E02 | Abroad ~7 months, no login: account disabled? | normal | 0/5/10 | 10/10/10 | Final | Baseline says the account stays active (wrong) and quotes an unrelated email line from the right document |
| E03 | Time limit for a sexual harassment complaint? | normal | 10/5/10 | 10/10/10 | Final | Baseline has the right quote but gives a section, not a page |
| E04 | Days to vacate hostel room after semester? | normal | 10/5/5 | 10/10/10 | Final | Baseline only pastes the quote with no direct answer; section, not page |
| E05 | BAJMC: maximum years to finish the degree? | normal | 10/5/10 | 10/10/10 | Final | Baseline gives a section, not a page |
| E06 | What CGPA do I need for honours? | hard: needs programme (expected clarify) | 10/5/5 | 5/5/0 | Baseline | Expected a clarify question. Final commits to SCSET and adds an unsupported "7"; Baseline lists all programmes instead of asking, and gives sections, not pages |
| E07 | Rent a bicycle on campus? Cost? | hard: not in documents (expected not_found + draft) | 10/10/5 | 10/10/10 | Final | Not-found case, so no source is correct; Final gives an email draft, Baseline only says "contact Campus Services" |
| E08 | mess mein breakfst kitne baje tak? | hard: Hinglish + typo | 10/10/10 | 10/10/10 | Tie | Both correct, with page 13 |
| E09 | Hostel resident: park car outside main gate? | hard: conflicting documents (newest wins) | 5/0/10 | 0/0/10 | Baseline | Key fact: parking right outside campus is prohibited (Discipline Rules p7). Baseline does not address outside-gate parking; Final says park outside the main gate (wrong); both cite the 2019 handbook, not the Discipline Rules |
| E10 | B.Tech alumnus joining MBA: discount? + health centre helpline | hard: two questions | 5/3/5 | 5/5/5 | Final | Both miss the 10% alumni scholarship and get the helpline right; Final splits the parts and drafts an email for part 1; Baseline has no draft and gives a section, not a page, for part 2 |
| E11 | BA LLB internship length → "and for MBA?" | hard: follow-up (turn 2 scored) | 0/5/0 | 10/10/10 | Final | Turn 2 scored. Baseline lost the context and gave the MBA programme duration; Final gives the 6-10 week internship with page 11 |
| E12 | Friend from another college stays overnight in my room? | hard: sounds personal, is a rule question | 10/5/10 | 10/10/10 | Final | Baseline gives a section, not a page |

## c) Totals (12 questions; per criterion max 120, overall max 360)

| Criterion | Baseline sum | Baseline avg /10 | Final sum | Final avg /10 |
|---|---|---|---|---|
| Correct | 85 | 7.1 | 100 | 8.3 |
| Source | 63 | 5.2 | 95 | 7.9 |
| Behaviour | 90 | 7.5 | 105 | 8.8 |
| **Overall** | **238** | **6.6** | **300** | **8.3** |

Final vs Baseline: **9 wins, 1 tie, 2 losses** (win/tie/loss by row total C+S+B).

On the 7 hard rows (E06-E12): Final wins 4 (E07, E10, E11, E12), ties 1 (E08), loses 2 (E06, E09).
On the 5 normal rows (E01-E05): Final wins all 5.

## d) Secondary: automatic label check (not the blind score)

This is each run's own pass/fail against the labels in `test-data/m3_eval.csv` (pass rule in `test-data/README.md`: right action, and where there is a key fact, the key fact found and the quote verified). It is a strict string check and is separate from the human blind scores above.

| ID | Baseline (M1) | M2 | Final (M3) |
|---|---|---|---|
| E01 | n/a | Pass | Fail |
| E02 | n/a | Pass | Pass |
| E03 | n/a | Pass | Pass |
| E04 | n/a | Pass | Pass |
| E05 | n/a | Fail | Pass |
| E06 | n/a | Fail | Fail |
| E07 | n/a | Pass | Pass |
| E08 | n/a | Pass | Pass |
| E09 | n/a | Fail | Fail |
| E10 | n/a | Fail | Fail |
| E11 | n/a | Fail | Fail |
| E12 | n/a | Pass | Pass |
| **Pass** | n/a | **7/12** | **7/12** |

- Baseline: the M1 baseline run has no pass column (its `outputs.jsonl` has no `pass` field and there is no scorecard), so it is skipped here.
- Final fails E01 and E11 on the key-fact text check (the label's key-fact sentence is not in the quote), even though the blind score gives Final Correct 10 on both.
- Other metrics from the run files (M2 → Final): right action 8/12 → 10/12; quote verified 7/10 → 9/10; document cited 7/10 → 8/10; format valid 11/11 → 12/12.

## e) Where Final is still wrong (Final Correct ≤ 5)

| ID | Final C | What Final said | Expected (label) |
|---|---|---|---|
| E06 | 5 | Answered directly: "minimum CGPA of 7.5 ... (or 7 ... depending on your specific program rules)", citing the SCSET UG rules p18. The "7" is unsupported and the SCSET rule is applied to everyone. | A clarify question asking which programme; the rule differs (SCSET UG 7.5 by end of sem 1/3; B.Tech SEAS 7.5 by end of sem 4; BBA-Honours is a separate degree). |
| E09 | 0 | "Not allowed to bring personal vehicles inside the campus ... all such vehicles must be parked outside the main gate", citing the 2019 Student Handbook p15. | No: parking right outside the campus is misconduct under the 2024 Discipline Rules p7; the newer document overrides the 2019 handbook. |
| E10 | 5 | Part 1: "I couldn't find this in the official documents" + email draft to the Finance Office. Part 2: helpline 0120-7199500 (correct). | Part 1: Alumni Scholarship, 10% of tuition fee for a PG programme (Scholarship Policy p3). Part 2: 0120-7199500. |
