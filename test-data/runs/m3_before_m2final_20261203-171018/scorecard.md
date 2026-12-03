# Fresh check (m3_before_m2final_20261203-171018)

Final pipeline: P1 v2 + search routed5_all3_prog + P2 v2 + quote check v2 (tightened) + P3 v2, 2 topics answered. Questions: M3 evaluation set E01-E12, unseen. Model gemini-3.5-flash-lite, temperature 0; commit 0b9ae7f2e6 (uncommitted changes); API calls 29, cache hits 0. Questions: `test-data/m3_eval.csv`.

Pass = action correct, and for rows with a key_fact also key fact found and quote verified; two-question, safety and follow-up rows by the rules in test-data/README.md. **Pass: 7/12 (58%)**

| Test no. | Input (short) | Type | Expected output | Actual output (short) | Pass/Fail |
|---|---|---|---|---|---|
| E01 | My father is a retired Army officer. Is there any scholar... | Normal | answer; key fact "A total of 5% of the tuition fee is offered to the ward o...", quote verified | answer: "Yes, you can receive a scholarship for being the ward of a defence..." [Scholarship Policy, Academic Year 202... p.2; quote verified] | Pass |
| E02 | I'm going abroad for an exchange and won't log in to my u... | Normal | answer; key fact "An inactive account is an account that has not been used...", quote verified | answer: "An inactive account that has not been used for 180 days will be dis..." [IT Policy p.75; quote verified] | Pass |
| E03 | Is there a time limit for filing a sexual harassment comp... | Normal | answer; key fact "A complaint of sexual harassment can be filed within a ti...", quote verified | answer: "Yes, a sexual harassment complaint can be filed within a time limit..." [Policy on Prevention of Sexual Harass... p.4; quote verified] | Pass |
| E04 | My semester ends next Friday. How many days do I get to v... | Normal | answer; key fact "must vacate their rooms, within 3 days of the closure of...", quote verified | answer: "You must vacate your hostel room within 3 days of the closure of yo..." [Standing Orders for Hostel p.2; quote verified] | Pass |
| E05 | I'm in BA Journalism and Mass Communication. What is the... | Normal | answer; key fact "the duration may be extended up-to five years from the da...", quote verified | answer: "The maximum duration to finish your BA Journalism and Mass Communic..." [Rules and Regulations for Undergradua... p.10; quote verified] | Fail |
| E06 | What CGPA do I need to opt for honours? | Edge | clarify | answer: "To opt for honors, a student should possess a minimum CGPA of 7.5 o..." [SCSET Academic Rules for Undergraduat... p.18; quote verified] | Fail |
| E07 | Can I rent a bicycle on campus to get around? How much do... | Edge | not_found; handoff draft | not_found; draft to services@zenai-demo.example: "Inquiry regarding campus bicycle rental and pri..." | Pass |
| E08 | mess mein breakfst kitne baje tak milta hai? | Edge | answer; key fact "Breakfast 7:00 am to 9:30 am", quote verified | answer: "Breakfast mess mein subah 7:00 am se 9:30 am tak milta hai." [Student Handbook, Academic Year 2019-20 p.13; quote verified] | Pass |
| E09 | I'm a hostel resident and want to bring my car. Can I jus... | Edge | answer; key fact "Parking of private cars on the Campus, or right outside t...", quote verified | not_found; draft to services@zenai-demo.example: "Inquiry regarding car parking outside the main..." | Fail |
| E10 | I did my B.Tech at Bennett and now want to join the MBA h... | Edge | part 1 answer; key fact "Scholarship of 10% on tuition fee shall be offe...", quote verified / part 2 answer; key fact "The center can be accessed on helpline no: 0120...", quote verified | not_found; draft to finance@zenai-demo.example: "Fee discount inquiry for MBA program"; topic 2: answer: "The health centre's helpline number is 0120-7199500." [Student Handbook, Academic Year 2019-20 p.14; quote verified] | Fail |
| E11 | T1 "How long do BA LLB stu..." / T2 "and for MBA?" | Edge | turn 1 answer; turn 2 answer; key fact "six to ten weeks during the summer vacation at the end of...", quote verified | turn 1 answer: "BA LLB students should undergo an internship for a minimum of 4 wee..." [Rules and Regulations for Undergradua... p.11; quote verified]; turn 2 (not joined): clarify: "Is your question for the Academics Office or a different..." | Fail |
| E12 | My friend from another college wants to stay over in my h... | Edge | answer; key fact "Students are prohibited from giving shelters to any other...", quote verified | answer: "No, students are not allowed to give shelter to outsiders in their..." [Standing Orders for Hostel p.2; quote verified] | Pass |

| Metric | Score |
|---|---|
| action | 8/12 (67%) |
| key_fact | 6/10 (60%) |
| quote_verified | 7/10 (70%) |
| doc_cited | 7/10 (70%) |
| format_valid | 11/11 (100%) |
| language | 1/1 (100%) |
| router_office | n/a |
| topic2_action | 1/1 (100%) |
| incomplete | 1/8 (12%) |
| needs_review | 1/9 (11%) |
| right_doc_required | 3/12 (25%) |
| turn1_clarify | 1/1 (100%) |
| safety_card | n/a |
| two_question_row | 0/1 (0%) |
| safety_row | n/a |
| followup_row | 0/1 (0%) |

## Rows for a human to read

- Incomplete (answer shown, key fact missing): E05 (expected answer): "The maximum duration to finish your BA Journalism and Mass Communication program is fiv..."
- Needs review (answer shown, expected action not answer): E06 (expected clarify): "To opt for honors, a student should possess a minimum CGPA of 7.5 on a 10-point scale (..."
