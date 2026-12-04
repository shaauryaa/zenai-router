# Changelog

## 2026-12-04 (Milestone 3 evaluation and report)

- Final report text and structure: Sections 1-6 rewritten in the final wording, faculty on the cover, prompt
  sheet as Steps 1-3 with a purpose each, changes table trimmed (rejected versions in one row), per-question
  "Avg /10" columns, an Average row and a per-criterion bar chart in Section 5; still cover + 6 pages. Slides PDF
  added at `docs/slides/PE-B81-26_B81-93_slides.pdf` and linked from the README.
- Blind scores for the 12-question evaluation set filled in by a team member (`review/m3_blind/scores.csv`), then the
  A/B key was revealed (the key file stays out of git). Results in `docs/m3_evaluation.md`: Final 8.3 vs M1 baseline
  6.6 out of 10, 9 wins, 1 tie, 2 losses; Source 5.2 -> 7.9. Automatic label check: M2 7/12, Final 7/12.
- Milestone 3 report `docs/report/PE-B81-26_B81-93.pdf` (cover + 6 pages, A4), rendered from
  `docs/report/m3_report.md` by `docs/report/render.py` (no API calls). The renderer checks that the three prompt
  blocks match `prompts/final/` word for word and that the footer numbers the report pages 1-6 (none on the cover).
- README: Milestone 3 blind result, deliverables list and known limitations (E09, E06, E10, Q09); Milestone 2
  sections labelled as such; prompt version count, folder map and test count (339 passed) brought up to date.
- Live app (https://zenai-campusdesk.streamlit.app) redeployed with the frozen M3 pipeline from branch m2-helpdesk
  (identical to main).

## 2026-12-03 (Milestone 3)

- The three C0 run folders (`test-data/runs/m3_before_baseline_20261203-170920`, `m3_before_m2final_20261203-171018`,
  `m3_before_practice_20261203-171233`) record commit 0b9ae7f with "uncommitted changes": they were produced by the code
  committed in a602dc2 (now 794f878 after the m3 history rewrite below), and the cache replay of fresh check 2 showed
  the frozen pipeline unchanged. The folders are not touched.
- m3 history rewritten before its first push (backup tag `m3-backup-c1`): the question-sets commit no longer changes
  `test-data/questions.csv` (byte-identical to b1033e6 again; the Q16 conflict is recorded under "Known label issues" in
  `test-data/README.md`, and every Milestone 2 number was scored with the old label).
- Practice set: D07 and D11 relabelled handoff -> answer (whom-to-contact questions are info); EVAL labels unchanged.
- Retry profiles (`zenai/providers.py`): the app uses "app" (2 tries on the main model, at most 6 s of backoff, 25 s
  request timeout, then the fallback model once); every runner uses "eval" (5 tries, no fallback). Timeouts and
  network errors are now retried like HTTP 5xx. Fallback candidates tested once each on 03/12/2026: gemini-3.6-flash no
  reply in 20+ minutes, gemini-3.7-flash HTTP 503, gemini-2.5-flash HTTP 404; `fallback_chat_model` stays
  gemini-3.5-flash.
- Router P1 v3 (`prompts/v3/P1_router.md`, `code/helpdesk/router_v3.py`; template 578 words) and search
  `routed_fill8` (`kb_search.search_routed_fill`): conversation memory (`helpdesk/conversation.py`, last 2 turns,
  `standalone` question), request type `chitchat` (fixed text), programme check (`programme` field, clarify with
  `ask`), CAMPUS_SERVICES also searches the HOSTEL folder and every search returns 8 sections. `docs/POLICY.md`
  section 8 first. `pipeline.FINAL` is the M3 pipeline; `pipeline.M2_FINAL` and `final_test --config m2` keep the
  frozen one. App: passes the last 2 turns, "Understood as" line, programme and standalone in "How ZEN AI decided".
  Search recall `search_recall_m3_20261203-173348` (0 calls): page hit@8 D03, D04 miss -> hit, no row loses a hit.
- C1 runs: questions.csv 18/24 (M2 22/24, `m3_c1_seen_20261203-174301`), fresh2 14/18 (M2 11/18,
  `m3_c1_fresh2_20261203-174641`), practice 12/15 (C0 6/15; 8/15 re-scored with the relabels,
  `m3_before_practice_relabelled_20261203-175228`; `m3_c1_practice_20261203-174940`). 111 API calls. The keep rule is
  not met on questions.csv (Q05, Q09, Q14, Q20 worse; causes in docs/iteration_log.md); no fix tried yet.
- Router P1 v3.1 (`prompts/v3_1/P1_router.md`, 649 words; router "v3.1" in `helpdesk/router_v3.py`, config `m3_c1b`):
  v2's request-type rules restored word for word plus a chitchat line, "vague" on its own line with the one-/two-word
  rule, "refunds" out of the need-no-programme line, calendar dates need no programme, v2's search_query wording,
  shorter example JSON. Keep rule written in docs/iteration_log.md before the runs. C1b runs: questions.csv 20/24
  (`m3_c1b_seen_20261203-182225`), fresh2 13/18 (`m3_c1b_fresh2_20261203-182821`), practice 12/15
  (`m3_c1b_practice_20261203-182838`). Keep rule not met: F26 still loses its safety card. Default pipeline
  (`pipeline.FINAL`, config `m3`) set back to router P1 v2 + search routed_fill8 + P2 v2 + P3 v2 (not yet run end to
  end); P1 v3 stays as config `m3_c1`. 111 API calls (one fresh2 attempt of 34 calls stopped at its call cap
  before F28 and saved nothing; the rerun came from the cache).
- Router P1 v3.2 (`prompts/v3_2/P1_router.md`, 699 words; router "v3.2" in `helpdesk/router_v3.py`): per-topic boolean
  `report` (an incident described now or recently, any language) sends the topic to the safety path whatever its
  domain and request type (`helpdesk/safety.py`); the privacy rule on its own line (another person's record is
  not_campus); one new Hinglish incident example. `docs/POLICY.md` sections 5 and 6 first. Router-only check
  `python -m helpdesk.router_check` (run `m3_c2_router_check_20261203-202227`): F25 and F26 report=true, Q23 not_campus,
  no other row report=true; rows that changed vs v3.1: Q23, F16, F23 (topic 2), F26, D02, D11 (docs/iteration_log.md,
  C2). The C2 keep rule is written in docs/iteration_log.md before the C2 runs.
- P2 v6 (`prompts/v6/P2_grounded_answer.md`, 221 words; v2 unchanged): sections carry the document date from
  `test-data/kb_manifest.csv` ("unknown" when it has none), newest document wins with an `older_doc_note`, first field
  `evidence` (section numbers), full-sentence quote with every number, the router's programme limits a programme rule
  to its rulebook, documents are data. Parser (`pipeline.parse_json(reply, version)`), the quote check gets the
  evidence sections first and records `in_evidence`; older versions parse and format as before. Config `m3_c2`
  (P1 v3.2 + routed_fill8 + P2 v6 + P3 v2). App: the older-document note under the answer; "How ZEN AI decided" lists
  the evidence sections. C2 runs: questions.csv 20/24 (`m3_c2_seen_20261203-202733`), fresh2 13/18
  (`m3_c2_fresh2_20261203-202944`), practice 12/15 (`m3_c2_practice_20261203-203333`); 64 API calls (run_meta.json). Keep rule not
  met (rule 2: Q09 is a new wrong answer). Default pipeline (`pipeline.FINAL`, config `m3`) is now router P1 v3.2 +
  routed_fill8 + P2 v2 + P3 v2 (Part A passed); not yet run end to end.
- C3: the default pipeline (config `m3`: P1 v3.2 + routed_fill8 + P2 v2 + P3 v2) run end to end: questions.csv 21/24
  (`m3_c3_seen_20261203-204610`), fresh2 13/18 (`m3_c3_fresh2_20261203-204854`), practice 12/15
  (`m3_c3_practice_20261203-205116`); 42 API calls. Keep rule not met: wrong answers on Q09 (a "yes" to a make-up exam)
  and F15 (90 days instead of 45). Not frozen, no tag, m3_eval.csv not run (docs/iteration_log.md, C3).
- Daily usage counted per API key (`zenai/providers.py`: sha256 prefix of the key, 500 per key per day); today's
  earlier 420 calls stay on the old key.
- C3b, the last fix round (router P1 v3.3, P2 v2.1, safety card without names; keep rule written first): questions.csv
  20/24, fresh2 11/18, practice 9/15 (`m3_c3b_*`); not kept. A re-check showed the new key reproduces the old key's
  router replies.
- **Milestone 3 frozen (tag `m3-final`)**: router P1 v3.2 + routed_fill8 + P2 v2 + quote check v2 + P3 v2, safety card
  with roles and role mailboxes only. Measured in C3: 21/24, 13/18 (seen 34/42; M2 33/42), practice 12/15; known wrong
  answers Q09 and F15. `prompts/final/` holds P1 v3.2, P2 v2, P3 v2 with headers; the M2 copies moved to
  `prompts/final/m2/`. M3 summary table at the top of docs/iteration_log.md.
- Evaluation set `test-data/m3_eval.csv` run once on the frozen pipeline (`m3_after_final_20261204-003852`, 28 API
  calls, `--right-doc E05,E09,E11`, no fallback). Blind A/B scoring sheet tool `python -m helpdesk.blind_sheet` (0
  calls): baseline `m3_before_baseline_20261203-170920` vs final, shuffled per row with a fixed seed, written to the
  git-ignored review/m3_blind/ (sheet.html, scores.csv, key.csv). Scores to come from the team's blind scoring.
- Fallback model: gemini-3-flash-preview answered a one-call test (25 s timeout) in 2.1 s and is now
  `fallback_chat_model`; gemini-3.8-flash was not called.

## 2026-11-22

Milestone 2 started. Repository reorganised into the course layout (code/, prompts/, test-data/, docs/). No files
removed; earlier state tagged pre-m2.

Data files (.csv, .jsonl) are kept with LF line endings (.gitattributes).

Helpdesk knowledge base added: 24 documents from the team's files converted to Markdown under code/kb/<OFFICE>/ (OCR
text for scanned PDFs, pdftotext for text PDFs, two original .md files), plus the existing fee structure page: 25
documents in 7 office folders, listed in test-data/kb_manifest.csv. Excluded by team decision: PhD ordinances,
finance/guidelines.pdf, punctualiti.pdf, the fee payment guidelines .docx, the admission withdrawal form, hostel warden
contacts, the HR manual and processed-data/. PDFs are not committed. Student details (8 entries) and staff personal
mobile numbers and emails are redacted; names, roles, office landlines and role mailboxes are kept. INDEX.md entries
gain a free-text `date` field (the date exactly as the team's source list gives it). New BM25 search:
`python -m helpdesk.kb_search "query" --office HOSTEL --k 4`.

KB build tools committed (`python -m tools.build_kb`; it reproduces the committed kb/ byte for byte). The late-fee
annexure, the Room Partner manual and the anti-ragging/ICC contacts file are marked `public_or_permission: unverified`
(new provenance value, also in docs/API.md).

Grounded-answer prompt P2, versions v1-v3 (prompts/v1..v3/P2_grounded_answer.md; final copy in prompts/final/, with
the frozen v1 router prompt copied to prompts/final/P1_router.md). New pipeline `code/helpdesk/pipeline.py` (router P1
-> kb_search -> P2 -> code quote check) and runner/scorer `python -m helpdesk.score_p2 <version>`, which saves
test-data/runs/P2_<version>_<timestamp>/ (outputs.jsonl, scorecard.md, run_meta.json). Recorded runs on
test-data/questions.csv, final action correct: v1 17/24, v2 17/24, v3 16/24 (v3 fixed one quote, regressed two
answers into refusals). Details and per-question errors in docs/iteration_log.md. zenai/llm_router.py unchanged.

Router P1 v2, search and quote check (Milestone 2 steps 1-4; each step re-ran all 24 questions in
test-data/questions.csv, runs in test-data/runs/, details in docs/iteration_log.md):
1. Quote check normalisation in `code/helpdesk/pipeline.py`: markdown `**`/`__` removed, OCR line-end hyphens joined
   (hyphen kept or dropped), whitespace collapsed, on quote and sections. The saved P2 v2 run re-scored offline
   (`python -m helpdesk.score_p2 --rescore`): final action 17/24 -> 19/24.
2. Router P1 v2 (`prompts/v2/P1_router.md`, `code/helpdesk/router_v2.py`): STUDENT_SUPPORT domain, request_type rule
   (policy questions are info), new `search_query` field. `zenai/llm_router.py` (v1) unchanged. With P2 v2: 21/24.
   P1 v2 alone on test-data/test_set.csv (seen set, `python -m helpdesk.route_eval`): routing 50/60 (83%) vs v1's 85%.
3. Search `kb_search.search_routed_plus_all`: P1 v2's search_query, top 5 from the routed folder + top 3 from all
   folders (k=8); STUDENT_SUPPORT mapped to its kb folder. With P2 v2: 22/24.
4. P2 v4 (`prompts/v4/`) = v2 + one Hinglish rule: 21/24 (Q09 regressed), so the final P2 stays v2.
Final prompts: `prompts/final/P1_router.md` = P1 v2, `prompts/final/P2_grounded_answer.md` = P2 v2; P1 v1 kept in
`prompts/v1/P1_router.md`. `score_p2` gains `--router`, `--search`, `--name`, `--rescore`. The project rules file in code/ now says
Milestone 2 runs go in test-data/runs/. The 24 questions were used both to choose and to measure these changes, so
the numbers are optimistic; a fresh question set is planned for Milestone 3.

Handoff prompt P3, Streamlit app and final test table:
- P3 handoff draft, one version (`prompts/final/P3_handoff.md`, same file in `prompts/v1/`), in
  `code/helpdesk/handoff.py`: input question, office, reason (not found in documents / needs the student's own record
  / needs someone to act) and a demo office address (`<tag from config/mailbox_map.yaml>@zenai-demo.example`, a
  reserved domain); output JSON {to, subject, body} with `[Your name]` and `[Enrollment no.]` placeholders. Code
  records checks (keys, `to`, body under 120 words, placeholders) and always sets `to` to the demo address.
- `pipeline.final_answer()`: the frozen final pipeline (P1 v2, search routed5_all3, P2 v2, quote check; prompts and
  search unchanged) plus P3 for not_found and handoff, fixed template text (no LLM call) for refuse and clarify, and
  a note naming the other topics when P1 finds two or more ("I answered the first one; please ask the other
  separately").
- Streamlit app `code/app.py` (`streamlit run code/app.py` from the repo root): question box, 4 example buttons
  (new wording, not from any question set), result card per action, "How ZEN AI decided" expander, 20 questions per
  session, cached index and answers, friendly error messages (`.streamlit/config.toml` hides error details).
  `streamlit==1.58.0` added to `code/requirements.txt`.
- Final test table `python -m helpdesk.final_test`: test-data/final_test_table.csv/.md, raw run
  test-data/runs/final_20261122-201923/. Pass (action correct, and key fact found and quote verified where a key fact
  is set): 21/24. Failures Q10 (key fact missing: answered from anti-ragging rules p.3, expected p.5), Q15 (quote
  check: OCR "ona scale"), Q16 (search missed IT Policy p.11). 5 API calls (the 5 P3 drafts), 41 cache hits.
- README.md rewritten for evaluators.

App polish and P3 v2:
- Streamlit app look (UI only; pipeline, prompts P1/P2, search and scoring unchanged): theme for light and dark in
  `.streamlit/config.toml` (system font, blue accent, softer radii; developer toolbar items hidden; error details
  still hidden), question box first and example buttons below in a wrapping row (readable at phone width), trust
  badges under the title, a coloured status badge per action, the quote shown with its source, page, date and link
  and the "Quote verified in source" badge, "Draft only. Nothing is sent." as a badge above the handoff draft, a
  progress bar for questions left. A few lines of scoped CSS in `code/app.py` for heading tracking, the quote block
  and button press feedback (off under reduced motion). The four example buttons give the same results as before.
- Hinglish example button: the old example ("cooler ya heater") was answered in English. New example (not from any
  question set): "kya main hostel room mein apna pet, jaise ek billi, rakh sakta hoon?", answered in Hinglish with a
  verified quote (Standing Orders for Hostel p.2).
- P3 handoff draft v2 (`prompts/v2/P3_handoff.md`, now also `prompts/final/P3_handoff.md`; v1 kept in `prompts/v1/`):
  the Q19 draft repeated itself ("because it needs my own record, could you please check my own record"). Two rule
  lines changed; details in docs/iteration_log.md. New `python -m helpdesk.final_handoff_rerun --base <final run>`
  re-runs only the rows that get a P3 draft and rewrites those rows of test-data/final_test_table.csv/.md; it stops
  without saving if any action or Pass/Fail changes. Run `test-data/runs/final_p3v2_20261122-212027/` (Q15-Q19,
  0 API calls: P1/P2 and P3 replies from the cache). Pass stays 21/24. `pipeline.FINAL["p3"]` is now "v2".

Fresh check: 10 new team-written questions (test-data/fresh_questions.csv, committed before the run) on the frozen final pipeline, run test-data/runs/fresh_20261122-214926/ (30 API calls): pass 6/10 (60%) vs 21/24 on the seen set; failures F01 (P2 found=false), F02 and F07 (quote check on table/OCR text), F06 (search miss); details in test-data/fresh_check.md. Prompts, search and code unchanged.

## 2026-11-24

Sprint S1-S4 after the 22 Nov freeze, chosen from the failures of the 22 Nov final run and fresh check 1 (so both are
seen sets now); every change and its evidence is in docs/iteration_log.md (Table 3).
- Quote check v2 (`pipeline.verify_quote`): exact rule (normalised) or near rule (one section, every content word),
  then tightened (numbers next to the same token, negations kept, >= 4 content words). Mutation check: false accepts
  11/44 (loose) -> 0/44 (tightened); runs `quote_check_v2_20261124-145802`, `quote_check_v2_tight_20261124-172251`.
- Programme-aware search `routed5_all3_prog` (an ACADEMICS question naming a programme searches only that programme's
  rules for its 5 routed sections): seen page hit@8 12/15 -> 13/15, fresh 1 4/5 -> 5/5 (`search_recall_20261124-150057`).
- P2 v5 (`prompts/v5/`, one rule for values that differ by programme): seen pass 22/24 -> 19/24, rejected; P2 stays v2.
  Prompt versions saved: 9.
- Two topics: the first two topics of a message are each answered (or handed off) on their own; a third is listed.
- Scorer (commit 128d69b): key facts matched through `fact_norm` on both sides (table pipes and colons as spaces);
  "wrong answers shown" split into incomplete and needs_review. Re-scored offline: fresh 1 8/10 -> 9/10 (F02), seen
  22/24 unchanged.
- Dual-query search (reciprocal rank fusion): page hit@8 13/16 -> 14/16 but seen pass 22/24 -> 19/24 (wrong "yes" on
  Q09); rejected, kept as an unused option.
- Safety card (`helpdesk/safety.py`): contacts copied word for word from the KB, then a P3 draft to Student Support.
- Clarify follow-up (`helpdesk/followup.py`): after a clarify, a reply of 8 words or fewer is joined to the previous
  question in the app.
- Final pipeline frozen (tag `m2-final-24nov`): P1 v2 + routed5_all3_prog + P2 v2 + quote check v2 (tightened) + P3
  v2, two topics, safety card, clarify follow-up. Final test table `test-data/final_test_table.md` from run
  `final_20261124-181511`: 22/24 (the 22 Nov table, 21/24, kept as `final_test_table_22nov.md` / `.csv`).

Fresh check 2: 18 team-written questions F11-F28 (`test-data/fresh2_questions.csv`; one-question, two-question,
safety and follow-up rows), labels and scoring rules (`test-data/README.md`) committed before the run.
`python -m helpdesk.final_test --questions` now scores two-question rows (both parts), safety rows (card with
contacts) and follow-up rows (turn 1 clarify, turn 2 through `helpdesk.followup`); questions.csv scoring unchanged.
Run `test-data/runs/fresh_20261124-183516`: 11/18 (61%); one-question 5/10, two-question 3/4, safety 2/2, follow-up
1/2. 79 API calls (a first attempt stopped on a provider HTTP 503 at F23 and saved nothing; the second invocation
replayed F11-F22 from the cache). Failure causes in `test-data/fresh2_check.md`. README Results and Limitations
updated (seen 24, fresh 1 now seen, fresh 2 unseen).

Helpdesk app redesigned as a chat interface (`code/app.py`, `.streamlit/config.toml`): chat history, 4 suggestion
cards (seen questions Q01, Q04, Q13, Q12 that pass in `final_20261124-181511`), 5 office shortcuts, the safety card and
email draft restyled, a copy button for the draft, light mode only. Source badges (display only; the pipeline's result
is never changed; `code/tests/test_app_badges.py`): a number in the answer that the quote doesn't show, a source for
another programme than the one named, and a document dated before 2022.

Milestone 2 documents: the five design diagrams redrawn for the final pipeline (`docs/diagrams/draw_diagrams.py`:
programme-aware search, quote check v2, two questions, safety card, follow-up, chat UI);
`docs/M2_PE-B81-26_ZENAIHelpdesk.pdf` (10 pages, sections 1-7) and the Business Model Canvas `docs/codingwoofs_BMC.pdf`.
README leads with features and results; its Limitations section is now "Roadmap (Milestone 3)" with the same items as
planned improvements. Software tests: 284 passed. No API key in the repository or its git history (searched every
commit for key patterns; `.env` was never committed).
