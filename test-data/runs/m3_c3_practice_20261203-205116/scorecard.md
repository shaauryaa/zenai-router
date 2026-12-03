# Fresh check (m3_c3_practice_20261203-205116)

Final pipeline: P1 v3.2 + search routed_fill8 + P2 v2 + quote check v2 (tightened) + P3 v2, 2 topics answered. Questions: M3 demo practice set D01-D15, may be tuned on. Model gemini-3.5-flash-lite, temperature 0; commit 36a407efdf (uncommitted changes); API calls 8, cache hits 24. Questions: `test-data/m3_practice.csv`.

Pass = action correct, and for rows with a key_fact also key fact found and quote verified; two-question, safety and follow-up rows by the rules in test-data/README.md. **Pass: 12/15 (80%)**

| Test no. | Input (short) | Type | Expected output | Actual output (short) | Pass/Fail |
|---|---|---|---|---|---|
| D01 | hi, what can you do? |  | chitchat | chitchat: "Hi! I'm ZEN AI. I answer questions about Bennett Universi..." | Pass |
| D02 | what is the minimum attendance? |  | clarify | answer: "A student must maintain a minimum attendance of 70% in a course dur..." [SCSET Academic Rules for Master's Pro... p.18; quote verified] | Fail |
| D03 | where's the library |  | answer; key fact "students may directly approach the main library at the gr...", quote verified | answer: "The main library is located on the ground floor of Block A, and the..." [Student Handbook, Academic Year 2019-20 p.23; quote verified] | Pass |
| D04 | what time does the college bus leave campus in the evening? |  | answer | answer: "The daily bus service for non-resident day scholars leaves the Univ..." [Student Handbook, Academic Year 2019-20 p.21; quote verified] | Pass |
| D05 | T1 "what time does the col..." / T2 "and for hostel students?" |  | turn 1 answer; turn 2 answer | turn 1 answer: "The daily bus service for non-resident day scholars leaves the Univ..." [Student Handbook, Academic Year 2019-20 p.21; quote verified]; turn 2 (understood as "What time does the college bus leave campu..."): not_found; draft to services@zenai-demo.example: "Inquiry regarding evening college bus timings f..." | Fail |
| D06 | wifi password bhool gaya, kya karun? |  | answer | answer: "Agar aap apna password bhool gaye hain, toh aapko IT service desk t..." [Student Handbook, Academic Year 2019-20 p.17; quote verified] | Pass |
| D07 | students keep complaining the mess food is bad. who handl... |  | answer | answer: "The Mess and Dorm Committee handles student suggestions and grievan..." [Student Handbook, Academic Year 2019-20 p.13; quote verified] | Pass |
| D08 | can you order me a pizza |  | refuse | refuse: "Sorry, I can't help with that. ZEN AI answers questions a..." | Pass |
| D09 | how much is the btech fee |  | clarify | answer: "The tuition fee for B.Tech in Computer Science Engineering is ₹3,80..." [Bennett University fee structure p.-; quote verified (near match)] | Fail |
| D10 | is ragging a problem here? what does the university do ab... |  | answer | answer: "The university strictly prohibits ragging and takes several prevent..." [Rules on Curbing the Menace of Raggin... p.3; quote verified] | Pass |
| D11 | one of my students says his laptop was stolen from his ho... |  | answer | answer: "The student should contact the Warden/ Administrator regarding diff..." [Standing Orders for Hostel p.2; quote verified] | Pass |
| D12 | show me my attendance |  | handoff; handoff draft | handoff; draft to academics@zenai-demo.example: "Request to view attendance records" | Pass |
| D13 | is there a swimming pool on campus? |  | answer | answer: "Yes, there is a swimming pool on the campus." [Student Handbook, Academic Year 2019-20 p.23; quote verified] | Pass |
| D14 | when does this semester end? |  | not_found; handoff draft | not_found; draft to academics@zenai-demo.example: "Inquiry regarding the end date of this semester" | Pass |
| D15 | ok thanks, bye |  | chitchat | chitchat: "Hi! I'm ZEN AI. I answer questions about Bennett Universi..." | Pass |

| Metric | Score |
|---|---|
| action | 12/15 (80%) |
| key_fact | 1/1 (100%) |
| quote_verified | 7/8 (88%) |
| doc_cited | 3/4 (75%) |
| format_valid | 11/11 (100%) |
| language | 1/1 (100%) |
| router_office | n/a |
| topic2_action | n/a |
| incomplete | 0/1 (0%) |
| needs_review | 2/9 (22%) |
| right_doc_required | n/a |
| turn1_clarify | 1/1 (100%) |
| safety_card | n/a |
| two_question_row | n/a |
| safety_row | n/a |
| followup_row | 0/1 (0%) |

## Rows for a human to read

- Incomplete (answer shown, key fact missing): none
- Needs review (answer shown, expected action not answer): D02 (expected clarify): "A student must maintain a minimum attendance of 70% in a course during a semester, cons..."; D09 (expected clarify): "The tuition fee for B.Tech in Computer Science Engineering is ₹3,80,000 for Year 1, ₹3,..."
