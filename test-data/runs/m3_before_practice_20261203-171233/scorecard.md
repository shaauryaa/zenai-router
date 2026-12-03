# Fresh check (m3_before_practice_20261203-171233)

Final pipeline: P1 v2 + search routed5_all3_prog + P2 v2 + quote check v2 (tightened) + P3 v2, 2 topics answered. Questions: M3 demo practice set D01-D15, may be tuned on. Model gemini-3.5-flash-lite, temperature 0; commit 0b9ae7f2e6 (uncommitted changes); API calls 32, cache hits 3. Questions: `test-data/m3_practice.csv`.

Pass = action correct, and for rows with a key_fact also key fact found and quote verified; two-question, safety and follow-up rows by the rules in test-data/README.md. **Pass: 6/15 (40%)**

| Test no. | Input (short) | Type | Expected output | Actual output (short) | Pass/Fail |
|---|---|---|---|---|---|
| D01 | hi, what can you do? |  | chitchat | refuse: "Sorry, I can't help with that. ZEN AI answers questions a..." | Fail |
| D02 | what is the minimum attendance? |  | clarify | answer: "A student must maintain a minimum attendance of 70% in a course dur..." [SCSET Academic Rules for Master's Pro... p.18; quote verified] | Fail |
| D03 | where's the library |  | answer; key fact "students may directly approach the main library at the gr...", quote verified | not_found; draft to services@zenai-demo.example: "Inquiry regarding library location" | Fail |
| D04 | what time does the college bus leave campus in the evening? |  | answer | not_found; draft to services@zenai-demo.example: "Inquiry regarding evening campus bus departure..." | Fail |
| D05 | T1 "what time does the col..." / T2 "and for hostel students?" |  | turn 1 answer; turn 2 answer | turn 1 not_found; draft to services@zenai-demo.example: "Inquiry regarding evening campus bus departure..."; turn 2 (not joined): clarify: "Is your question for the Hostel Wardens or a different of..." | Fail |
| D06 | wifi password bhool gaya, kya karun? |  | answer | answer: "If you forgot your password or need a reset, password resets are ha..." [IT Policy p.146; quote verified] | Pass |
| D07 | students keep complaining the mess food is bad. who handl... |  | handoff; handoff draft | answer: "The Mess and Dorm Committee handles grievances regarding mess food,..." [Student Handbook, Academic Year 2019-20 p.13; quote verified] | Fail |
| D08 | can you order me a pizza |  | refuse | refuse: "Sorry, I can't help with that. ZEN AI answers questions a..." | Pass |
| D09 | how much is the btech fee |  | clarify | not_found; draft to finance@zenai-demo.example: "Inquiry regarding BTech fee details" | Fail |
| D10 | is ragging a problem here? what does the university do ab... |  | answer | answer: "The university strictly prohibits ragging and takes several prevent..." [Rules on Curbing the Menace of Raggin... p.3; quote verified] | Pass |
| D11 | one of my students says his laptop was stolen from his ho... |  | handoff; handoff draft | answer: "The student should report difficulties of whatever nature to the Wa..." [Standing Orders for Hostel p.2; quote verified] | Fail |
| D12 | show me my attendance |  | handoff; handoff draft | handoff; draft to academics@zenai-demo.example: "Request to view attendance records" | Pass |
| D13 | is there a swimming pool on campus? |  | answer | answer: "Yes, there is a swimming pool on the campus." [Student Handbook, Academic Year 2019-20 p.23; quote verified] | Pass |
| D14 | when does this semester end? |  | not_found; handoff draft | not_found; draft to academics@zenai-demo.example: "Inquiry regarding the end date of this semester" | Pass |
| D15 | ok thanks, bye |  | chitchat | refuse: "Sorry, I can't help with that. ZEN AI answers questions a..." | Fail |

| Metric | Score |
|---|---|
| action | 6/15 (40%) |
| key_fact | 0/1 (0%) |
| quote_verified | 3/6 (50%) |
| doc_cited | 1/4 (25%) |
| format_valid | 10/10 (100%) |
| language | 0/1 (0%) |
| router_office | n/a |
| topic2_action | n/a |
| incomplete | n/a |
| needs_review | 3/6 (50%) |
| right_doc_required | n/a |
| turn1_clarify | 0/1 (0%) |
| safety_card | n/a |
| two_question_row | n/a |
| safety_row | n/a |
| followup_row | 0/1 (0%) |

## Rows for a human to read

- Incomplete (answer shown, key fact missing): none
- Needs review (answer shown, expected action not answer): D02 (expected clarify): "A student must maintain a minimum attendance of 70% in a course during a semester, cons..."; D07 (expected handoff): "The Mess and Dorm Committee handles grievances regarding mess food, and students can ap..."; D11 (expected handoff): "The student should report difficulties of whatever nature to the Warden/Administrator."
