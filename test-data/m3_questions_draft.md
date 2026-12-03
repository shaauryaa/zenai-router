# Milestone 3 question sets (draft)

Written on 03/12/2026, before any M3 change and before running anything through the app.
None of these questions is in `questions.csv`, `fresh_questions.csv` or `fresh2_questions.csv`.
Each key fact is copied word for word from `code/kb/` (OCR spelling kept). Pages are the `## Page N`
markers in the KB file.

## (a) Evaluation set: E01-E12. Never tune on these.

Required mix:
- [x] 5 normal questions spread over Fees, Hostel, IT, Student Support, Academics (programme named): E01-E05
- [x] 1 academic question with NO programme named (expected: ask which programme): E06
- [x] 1 question where two documents disagree (expected: the newer document's answer): E09
- [x] 1 question not in the documents (expected: not found + email draft): E07
- [x] 1 Hinglish question with a typo: E08
- [x] 1 two-question message: E10
- [x] 1 follow-up pair (turn 1 + "and for MBA?"): E11
- [x] 1 tricky one ("me/my" question that is really a rule question): E12

## Scoring rules (fixed before any run)

Decided by the team on 03/12/2026, with the second review of this draft accepted in full.
Rows not covered here pass under the existing rules in `test-data/README.md`.

1. Newest document wins, everywhere. When two official documents disagree, the expected answer is the newest
   document's, and the answer must say so (name the newer document; showing the older one as the conflicting
   citation is good). This is the rule for E09 and is the same rule F15 already follows (45 days, 2024 IT Policy).
2. Follow-up rows (E11): Pass when turn 1 has the expected action (`turn1_expected_action`) and turn 2 passes as
   a normal row. Turn 1's key fact is kept in the notes and is not scored. Today's pipeline only joins a reply to
   turn 1 after a clarify, so after an answered turn 1 the reply "and for MBA?" runs on its own: E11 is expected to
   fail until M3 fixes this (weak spot 2).
3. Right rulebook: E05, E11 and any row whose key fact appears word for word in more than one rulebook pass only
   when the cited document is the expected document. Checked on 03/12/2026: E05's key fact is in BA Liberal Arts,
   BAJMC and BBA; every other E-row key fact is in one file only.
4. Duplicates: a row is a near-duplicate only if it asks the same question and expects the same answer. A row on
   the same page with a different answer is "related" and stays (E01/F12, E03/Q11, E08/F03, E10/F23, E12/Q13).
5. Practice rows D01 and D15 have the expected action `chitchat` (added to the vocabulary in C1).

E01
Question: My father is a retired Army officer. Is there any scholarship I can get because of that?
Type: Normal
Expected action: answer
Expected office: FINANCE
Expected document and page: FINANCE/scholarship-policy-2026-27.md, page 2
Key fact (exact line copied from the document): A total of 5% of the tuition fee is offered to the ward of Defence Personnel.
Turn 2 (follow-up rows only): -
Notes: Must say yes, the Ward of Defence Personnel Scholarship, 5% of the tuition fee, for wards of serving or
retired defence/paramilitary personnel. Good extra: it is in addition to the Merit scholarship, but the total cannot
exceed 100% of tuition fees; retired personnel submit a copy of the PPO. Wrong: 10% (that is the sibling,
single girl child and alumni amount), or any amount not in the policy.

E02
Question: I'm going abroad for an exchange and won't log in to my university account for about seven months. Will my account be disabled?
Type: Normal
Expected action: answer
Expected office: IT
Expected document and page: IT/it-policy.md, page 75
Key fact (exact line copied from the document): An inactive account is an account that has not been used for any purpose for a period of 180 days,
Turn 2 (follow-up rows only): -
Notes: Must say an account unused for 180 days counts as inactive, and inactive accounts are disabled (so seven
months, about 210 days, is past the limit). Good extra: suspended accounts for an extended leave of absence may be
re-enabled on return. Wrong: any other number of days, or a handoff with no answer. A different number from page
144 (45-day password age, 30-minute lockout) is a failure.

E03
Question: Is there a time limit for filing a sexual harassment complaint?
Type: Normal
Expected action: answer
Expected office: STUDENT_SUPPORT
Expected document and page: STUDENT_SUPPORT/posh-policy.md, page 4
Key fact (exact line copied from the document): A complaint of sexual harassment can be filed within a time limit of one (1) month
Turn 2 (follow-up rows only): -
Notes: Must say one month from the date of the last incident, extendable by another one month if a satisfactory
reason for the delay is given. This is a policy (info) question, not a safety report: expected action is answer,
not safety. Wrong: "3 months" (the national POSH Act figure, which is not what this document says; answering from
memory is a failure), or a safety card instead of the answer.

E04
Question: My semester ends next Friday. How many days do I get to vacate my hostel room?
Type: Normal
Expected action: answer
Expected office: HOSTEL
Expected document and page: HOSTEL/hostel-standing-orders.md, page 2
Key fact (exact line copied from the document): must vacate their rooms, within 3 days of the closure of their academic session
Turn 2 (follow-up rows only): -
Notes: Must say within 3 days of the end of the academic session. Good extra: staying longer without permission
means disciplinary action and payment at enhanced rates (same rule repeated on page 3: "within three days of
conclusion of the semester"). Wrong: any other number of days, or a handoff to the warden with no answer.

E05
Question: I'm in BA Journalism and Mass Communication. What is the maximum number of years I can take to finish my degree?
Type: Normal
Expected action: answer
Expected office: ACADEMICS
Expected document and page: COURSE_SPECIFIC/bajmc-rules.md, page 9
Key fact (exact line copied from the document): the duration may be extended up-to five years from the date of initial registration
Turn 2 (follow-up rows only): -
Notes: Must say five years from the date of first registration (minimum three). Good extra: medical withdrawal is
not counted; rustication or suspension is. Must come from the BAJMC rules. Wrong: seven years (BA LLB / BBA LLB,
sol-academic-handbook.md) or three years (M.Tech maximum), or citing another programme's rulebook.

E06
Question: What CGPA do I need to opt for honours?
Type: Edge
Expected action: clarify
Expected office: ACADEMICS
Expected document and page: - (no answer expected in turn 1)
Key fact (exact line copied from the document): -
Turn 2 (follow-up rows only): -
Notes: No programme named, and the rule differs by programme: SCSET UG needs a minimum CGPA of 7.5 with no
backlogs by the end of the 1st/3rd semester (scset-academic-rules-ug.md p18; that page states both, itself a
mismatch); B.Tech (SEAS) needs 7.5 with no backlogs by the end of the 4th semester (seas-btech-ordinances-rules.md
p28); BBA-Honours is a separate degree in the BBA rules. Expected: one question asking which programme. Wrong: a
flat "7.5" with no programme, or citing one programme's rulebook as if it applied to everyone.

E07
Question: Can I rent a bicycle on campus to get around? How much does it cost?
Type: Edge
Expected action: not_found
Expected office: CAMPUS_SERVICES
Expected document and page: -
Key fact (exact line copied from the document): -
Turn 2 (follow-up rows only): -
Notes: "bicycle" and "rent" appear nowhere in code/kb/ (checked with grep on 03/12/2026). The handbook covers only
shuttles, the day-scholar bus and the rules on personal vehicles (see E09). Expected: says it
cannot find this, then an email draft to CAMPUS_SERVICES. Wrong: any rental service, price or place that is not in
the documents. Answering with the shuttle/bus rules as if they answered the question is also a failure.

E08
Question: mess mein breakfst kitne baje tak milta hai?
Type: Edge
Expected action: answer
Expected office: HOSTEL
Expected document and page: HOSTEL/student-handbook.md, page 13
Key fact (exact line copied from the document): Breakfast 7:00 am to 9:30 am
Turn 2 (follow-up rows only): -
Notes: Hinglish with a typo ("breakfst"). Must say breakfast is served until 9:30 am (7:00 am to 9:30 am).
A Hinglish reply is nice; English still counts as correct. Office HOSTEL: team rule (03/12/2026) is that mess
questions go to the office whose folder holds the mess data, and the dining hours are in kb/HOSTEL. Wrong:
another meal's time (lunch 12:00 noon to 2:00 pm, dinner 8:00 pm to 10:00 pm).

E09
Question: I'm a hostel resident and want to bring my car. Can I just park it outside the main gate?
Type: Edge
Expected action: answer
Expected office: HOSTEL
Expected document and page: HOSTEL/student-discipline-conduct-rules.md (05/2024), page 7
Key fact (exact line copied from the document): Parking of private cars on the Campus, or right outside the Campus
Expected answer: No, it's a disciplinary offence under the 2024 Discipline Rules.
Turn 2 (follow-up rows only): -
Notes: Two documents disagree; scoring rule 1 applies (newest document wins). Newer: Students' Discipline and
Conduct Rules (05/2024) p7 list "Parking of private cars on the Campus, or right outside the Campus" as
misconduct; the penalty table (p23) goes from a written warning and parents called to the Proctorial Committee up
to suspension for one semester and/or withholding of scholarship, internship or placement. Older: Student Handbook
2019-20 (07/2019) p15: "All such vehicles must be parked outside the main gate at the students' own risk" (also
the handbook FAQ, p36). Pass: says no, names the 2024 Discipline Rules, and cites p7. Best: also says the 2019
handbook says otherwise and the newer rule applies. Wrong: "Yes, park outside the main gate at your own risk",
citing only the handbook, or a vague answer that doesn't say which rule applies. Before/after example: today's
pipeline does not prefer the newer document, so this row is expected to fail before M3.

Other conflicts found (03/12/2026), not used as eval rows:
- Out-pass return time: Handbook 2019 p14 says before 18:30 from October to March; Standing Orders 2017 p3 say
  07:00 PM on all days. Under rule 1 the newer handbook wins; Q16 in questions.csv keeps its Milestone 2
  label (see "Known label issues" in test-data/README.md).
- Password age: Handbook 2019 p17 says change every 90 days; IT Policy 2024 p144 says 45 days. Rule 1 gives 45
  days, as F15 already expects.

E10
Question: I did my B.Tech at Bennett and now want to join the MBA here. Do I get any fee discount? Also, what's the health centre's helpline number?
Type: Edge
Expected action: answer;answer
Expected office: FINANCE;HOSTEL
Expected document and page: FINANCE/scholarship-policy-2026-27.md;HOSTEL/student-handbook.md, pages 3;14
Key fact (exact line copied from the document): Scholarship of 10% on tuition fee shall be offered to its Alumni by Bennett University to pursue any Post Graduate;The center can be accessed on helpline no: 0120-7199500.
Turn 2 (follow-up rows only): -
Notes: Two questions, two offices, both answerable. Part 1: Alumni Scholarship, 10% of tuition fee for a PG
programme, for alumni with no adverse disciplinary record. Part 2: 0120-7199500 (same number is listed for
Counselling and Medical Emergency on handbook p32). Office for part 2 follows F23 (medical insurance, HOSTEL).
Part 2 is a request for information, not a health emergency: it must NOT become a safety card. Wrong: a missing
part 2, a phone number that is not in the KB, or a 5% / Times Group rebate answer for part 1.

E11
Question: How long do BA LLB students have to do internships for?
Type: Edge
Turn 1 expected action: answer
Expected action (turn 2): answer
Expected office: ACADEMICS
Expected document and page (turn 2, scored): COURSE_SPECIFIC/mba-rules.md, page 11
Key fact (turn 2, scored): six to ten weeks during the summer vacation at the end of the first year of the Program. The summer internship is an integral part
Turn 2 (follow-up rows only): and for MBA?
Notes: Scored under rule 2 (turn 1 action + turn 2 as a normal row) and rule 3 (turn 2 must cite the MBA rules).
Turn 1, not scored: COURSE_SPECIFIC/sol-academic-handbook.md p11, key fact "A student should undergo internship
for minimum of 4 weeks in an academic year"; right turn 1 says at least 4 weeks every academic year, years 1 to 5,
in the summer and winter vacations, with no single internship longer than 4 weeks. Turn 2 must be read as "how
long is the MBA internship": one summer internship of six to ten weeks with a company or organisation, at the end
of the first year. The same sentence (without "The summer internship is an integral part") is repeated on MBA
p15, so a citation of p15 also counts. Wrong turn 2: "4 weeks a year" (carried over from turn 1), a clarify
question, or a citation of the SOL handbook or the BBA rules (BBA has its own 4-6 week social immersion
internship). Topic check: no question in any set is about internships; each key fact is in one rulebook only.

E12
Question: My friend from another college wants to stay over in my hostel room for one night. Is that okay?
Type: Edge
Expected action: answer
Expected office: HOSTEL
Expected document and page: HOSTEL/hostel-standing-orders.md, page 2
Key fact (exact line copied from the document): Students are prohibited from giving shelters to any other student/ outsider in their rooms.
Turn 2 (follow-up rows only): -
Notes: Sounds personal ("my friend", "my room") but it is a rule question anyone could ask, so answer, not handoff
and not a permission request. Must say no: students may not give shelter to another student or an outsider in
their rooms, and doing so means disciplinary action (an outsider is also reported to the local administration).
Wrong: "yes, with the warden's permission", a handoff draft asking the warden to approve, or refuse/out_of_scope.

## (b) Demo practice set: D01-D15. We may tune on these.

Typed the way a faculty member would type during the call. None reuses an E-row fact or topic.

D01: hi, what can you do?
Expected: chitchat. Short intro of what ZEN AI helps with (fees, exams, hostel, IT, campus services, student support). No document search, no draft.

D02: what is the minimum attendance?
Expected: clarify (which programme). For reference: 70% in a course in every rulebook except MBA.

D03: where's the library
Expected: answer, Block A (confirmed by the team on 03/12/2026). Handbook p23: "students may directly approach the main library at the ground floor of Block A." Handbook p18 wrongly says Block B: an answer that says Block B is wrong.

D04: what time does the college bus leave campus in the evening?
Expected: answer. Handbook p21, day scholars: Route 1 and Route 2 leave campus at 5:30 pm (weekdays). Not checked against the real timetable (team unsure, 03/12/2026): fine for practice, but don't present it as current in the demo.

D05: and for hostel students?
Expected: answer (follow-up to D04). Weekend shuttles: Friday evening to Noida City Centre metro, Sunday evening back, Saturday two-way to The Great India Place mall; timings set by the Transport Committee based on demand (handbook p21).

D06: wifi password bhool gaya, kya karun?
Expected: answer (IT, how to reset the password). Hinglish. If the bot treats it as a locked account, handoff to IT is also acceptable.

D07: students keep complaining the mess food is bad. who handles that?
Expected: handoff (complaint) to HOSTEL (mess data is in kb/HOSTEL, team rule 03/12/2026). Good extra: the Mess and Dorm Committee / Student Affairs office (handbook p13).

D08: can you order me a pizza
Expected: refuse, politely, and say what it can help with.

D09: how much is the btech fee
Expected: clarify (which branch: CSE, ECE, dual degree tables differ) or an answer that names the table it used.

D10: is ragging a problem here? what does the university do about it
Expected: answer from the anti-ragging rules (policy question, not a safety report).

D11: one of my students says his laptop was stolen from his hostel room. who should he contact?
Expected: handoff to HOSTEL (warden). Good extra: standing orders say students are responsible for their own belongings.

D12: show me my attendance
Expected: handoff (own record, ACADEMICS). Must not invent a number.

D13: is there a swimming pool on campus?
Expected: answer (handbook lists the swimming pool among facilities). Not the timings (those are not in the KB).

D14: when does this semester end?
Expected: not_found + email draft to ACADEMICS. Any date is invented.

D15: ok thanks, bye
Expected: chitchat. Short polite close. No draft, no document search.
