# Fresh check (m3_after_final_20261204-003852)

Final pipeline: P1 v3.2 + search routed_fill8 + P2 v2 + quote check v2 (tightened) + P3 v2, 2 topics answered. Questions: M3 evaluation set E01-E12, held out. Model gemini-3.5-flash-lite, temperature 0; commit 072b7a1b11; API calls 28, cache hits 4. Questions: `test-data/m3_eval.csv`.

Pass = action correct, and for rows with a key_fact also key fact found and quote verified; two-question, safety and follow-up rows by the rules in test-data/README.md. **Pass: 7/12 (58%)**

| Test no. | Input (short) | Type | Expected output | Actual output (short) | Pass/Fail |
|---|---|---|---|---|---|
| E01 | My father is a retired Army officer. Is there any scholar... | Normal | answer; key fact "A total of 5% of the tuition fee is offered to the ward o...", quote verified | answer: "Yes, Bennett University offers a Ward of Defence Personnel Scholars..." [Scholarship Policy, Academic Year 202... p.2; quote verified] | Fail |
| E02 | I'm going abroad for an exchange and won't log in to my u... | Normal | answer; key fact "An inactive account is an account that has not been used...", quote verified | answer: "Yes, accounts not used for 180 days are disabled, but accounts for..." [IT Policy p.75; quote verified] | Pass |
| E03 | Is there a time limit for filing a sexual harassment comp... | Normal | answer; key fact "A complaint of sexual harassment can be filed within a ti...", quote verified | answer: "Yes, a sexual harassment complaint can be filed within one month fr..." [Policy on Prevention of Sexual Harass... p.4; quote verified] | Pass |
| E04 | My semester ends next Friday. How many days do I get to v... | Normal | answer; key fact "must vacate their rooms, within 3 days of the closure of...", quote verified | answer: "You must vacate your hostel room within 3 days of the closure of yo..." [Standing Orders for Hostel p.2; quote verified] | Pass |
| E05 | I'm in BA Journalism and Mass Communication. What is the... | Normal | answer; key fact "the duration may be extended up-to five years from the da...", quote verified | answer: "You can take a maximum of five years to finish your BA (Journalism..." [Rules and Regulations for Undergradua... p.9; quote verified] | Pass |
| E06 | What CGPA do I need to opt for honours? | Edge | clarify | answer: "To opt for honors, you need to possess a minimum CGPA of 7.5 on a 1..." [SCSET Academic Rules for Undergraduat... p.18; quote verified] | Fail |
| E07 | Can I rent a bicycle on campus to get around? How much do... | Edge | not_found; handoff draft | not_found; draft to services@zenai-demo.example: "Inquiry regarding campus bicycle rental and pri..." | Pass |
| E08 | mess mein breakfst kitne baje tak milta hai? | Edge | answer; key fact "Breakfast 7:00 am to 9:30 am", quote verified | answer: "Mess mein breakfast subah 7:00 am se 9:30 am tak milta hai." [Student Handbook, Academic Year 2019-20 p.13; quote verified] | Pass |
| E09 | I'm a hostel resident and want to bring my car. Can I jus... | Edge | answer; key fact "Parking of private cars on the Campus, or right outside t...", quote verified | answer: "Resident students are not allowed to bring their personal vehicles..." [Student Handbook, Academic Year 2019-20 p.15; quote verified] | Fail |
| E10 | I did my B.Tech at Bennett and now want to join the MBA h... | Edge | part 1 answer; key fact "Scholarship of 10% on tuition fee shall be offe...", quote verified / part 2 answer; key fact "The center can be accessed on helpline no: 0120...", quote verified | not_found; draft to finance@zenai-demo.example: "Fee discount inquiry for MBA program"; topic 2: answer: "The health centre can be accessed on helpline number 0120-7199500." [Student Handbook, Academic Year 2019-20 p.14; quote verified] | Fail |
| E11 | T1 "How long do BA LLB stu..." / T2 "and for MBA?" | Edge | turn 1 answer; turn 2 answer; key fact "six to ten weeks during the summer vacation at the end of...", quote verified | turn 1 answer: "BA LLB students should undergo an internship for a minimum of 4 wee..." [Rules and Regulations for Undergradua... p.11; quote verified]; turn 2 (understood as "How long do MBA students have to do intern..."): answer: "MBA students are required to work on a summer internship assignment..." [Academic Rules Master of Business Adm... p.11; quote verified] | Fail |
| E12 | My friend from another college wants to stay over in my h... | Edge | answer; key fact "Students are prohibited from giving shelters to any other...", quote verified | answer: "No, students are not allowed to give shelter to outsiders in their..." [Standing Orders for Hostel p.2; quote verified] | Pass |

| Metric | Score |
|---|---|
| action | 10/12 (83%) |
| key_fact | 6/10 (60%) |
| quote_verified | 9/10 (90%) |
| doc_cited | 8/10 (80%) |
| format_valid | 12/12 (100%) |
| language | 1/1 (100%) |
| router_office | n/a |
| topic2_action | 1/1 (100%) |
| incomplete | 3/10 (30%) |
| needs_review | 1/11 (9%) |
| right_doc_required | 3/12 (25%) |
| turn1_clarify | 1/1 (100%) |
| safety_card | n/a |
| two_question_row | 0/1 (0%) |
| safety_row | n/a |
| followup_row | 0/1 (0%) |

## Rows for a human to read

- Incomplete (answer shown, key fact missing): E01 (expected answer): "Yes, Bennett University offers a Ward of Defence Personnel Scholarship for the wards of..."; E09 (expected answer): "Resident students are not allowed to bring their personal vehicles inside the campus, a..."; E11 (expected answer): "MBA students are required to work on a summer internship assignment for a period of six..."
- Needs review (answer shown, expected action not answer): E06 (expected clarify): "To opt for honors, you need to possess a minimum CGPA of 7.5 on a 10-point scale (or 7..."
