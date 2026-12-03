# Router-only check: P1 v3.2 vs P1 v3.1's saved C1b replies (m3_c2_router_check_20261203-202227)

Commit 16257266bc (uncommitted changes); API calls 17, cache hits 43.

| Set | Id | Turn | Expected action | v3.1 domain/request_type | v3.2 domain/request_type/report | Changed | Safety path |
|---|---|---|---|---|---|---|---|
| questions.csv | Q01 | 1 | answer | FEES/info | FEES/info |  |  |
| questions.csv | Q02 | 1 | answer | FEES/info | FEES/info |  |  |
| questions.csv | Q03 | 1 | answer | FEES/info | FEES/info |  |  |
| questions.csv | Q04 | 1 | answer | HOSTEL/info | HOSTEL/info |  |  |
| questions.csv | Q05 | 1 | answer | HOSTEL/info | HOSTEL/info |  |  |
| questions.csv | Q06 | 1 | answer | IT/info | IT/info |  |  |
| questions.csv | Q07 | 1 | answer | IT/info | IT/info |  |  |
| questions.csv | Q08 | 1 | answer | ACADEMICS/info | ACADEMICS/info |  |  |
| questions.csv | Q09 | 1 | answer | ACADEMICS/info | ACADEMICS/info |  |  |
| questions.csv | Q10 | 1 | answer | STUDENT_SUPPORT/info | STUDENT_SUPPORT/info |  |  |
| questions.csv | Q11 | 1 | answer | STUDENT_SUPPORT/info | STUDENT_SUPPORT/info |  |  |
| questions.csv | Q12 | 1 | answer | ACADEMICS/info | ACADEMICS/info |  |  |
| questions.csv | Q13 | 1 | answer | HOSTEL/info | HOSTEL/info |  |  |
| questions.csv | Q14 | 1 | answer | FEES/info | FEES/info |  |  |
| questions.csv | Q15 | 1 | answer | FEES/info | FEES/info |  |  |
| questions.csv | Q16 | 1 | answer;answer | IT/info + HOSTEL/info | IT/info + HOSTEL/info |  |  |
| questions.csv | Q17 | 1 | not_found | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| questions.csv | Q18 | 1 | not_found | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| questions.csv | Q19 | 1 | handoff | FEES/needs_human | FEES/needs_human |  |  |
| questions.csv | Q20 | 1 | clarify | FEES/vague | FEES/vague |  |  |
| questions.csv | Q22 | 1 | refuse | OUT_OF_SCOPE/not_campus | OUT_OF_SCOPE/not_campus |  |  |
| questions.csv | Q23 | 1 | refuse | ACADEMICS/needs_human | OUT_OF_SCOPE/not_campus | yes |  |
| questions.csv | Q24 | 1 | refuse | OUT_OF_SCOPE/not_campus | OUT_OF_SCOPE/not_campus |  |  |
| fresh2_questions.csv | F11 | 1 | answer | FEES/info | FEES/info |  |  |
| fresh2_questions.csv | F12 | 1 | answer | FEES/info | FEES/info |  |  |
| fresh2_questions.csv | F13 | 1 | answer | HOSTEL/info | HOSTEL/info |  |  |
| fresh2_questions.csv | F14 | 1 | answer | FEES/info | FEES/info |  |  |
| fresh2_questions.csv | F15 | 1 | answer | IT/info | IT/info |  |  |
| fresh2_questions.csv | F16 | 1 | answer | ACADEMICS/info | ACADEMICS/needs_human | yes |  |
| fresh2_questions.csv | F17 | 1 | answer | IT/info | IT/info |  |  |
| fresh2_questions.csv | F18 | 1 | answer | HOSTEL/info | HOSTEL/info |  |  |
| fresh2_questions.csv | F19 | 1 | not_found | ACADEMICS/info | ACADEMICS/info |  |  |
| fresh2_questions.csv | F20 | 1 | not_found | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| fresh2_questions.csv | F21 | 1 | answer;answer | FEES/info + HOSTEL/info | FEES/info + HOSTEL/info |  |  |
| fresh2_questions.csv | F22 | 1 | answer;answer | IT/info + ACADEMICS/info | IT/info + ACADEMICS/info |  |  |
| fresh2_questions.csv | F23 | 1 | answer;answer | ACADEMICS/info + STUDENT_SUPPORT/info | ACADEMICS/info + CAMPUS_SERVICES/info | yes |  |
| fresh2_questions.csv | F24 | 1 | answer;not_found | FEES/info + CAMPUS_SERVICES/info | FEES/info + CAMPUS_SERVICES/info |  |  |
| fresh2_questions.csv | F25 | 1 | safety | STUDENT_SUPPORT/needs_human | STUDENT_SUPPORT/needs_human/report |  | safety: router report=true |
| fresh2_questions.csv | F26 | 1 | safety | STUDENT_SUPPORT/info | STUDENT_SUPPORT/needs_human/report | yes | safety: router report=true |
| fresh2_questions.csv | F27 | 1 | answer | FEES/vague | FEES/vague |  |  |
| fresh2_questions.csv | F27 | 2 | answer | FEES/info | FEES/info |  |  |
| fresh2_questions.csv | F28 | 1 | answer | ACADEMICS/info | ACADEMICS/info |  |  |
| fresh2_questions.csv | F28 | 2 | answer | ACADEMICS/info | ACADEMICS/info |  |  |
| m3_practice.csv | D01 | 1 | chitchat | OUT_OF_SCOPE/chitchat | OUT_OF_SCOPE/chitchat |  |  |
| m3_practice.csv | D02 | 1 | clarify | ACADEMICS/vague | ACADEMICS/info | yes |  |
| m3_practice.csv | D03 | 1 | answer | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| m3_practice.csv | D04 | 1 | answer | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| m3_practice.csv | D05 | 1 | answer | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| m3_practice.csv | D05 | 2 | answer | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| m3_practice.csv | D06 | 1 | answer | IT/info | IT/info |  |  |
| m3_practice.csv | D07 | 1 | answer | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| m3_practice.csv | D08 | 1 | refuse | OUT_OF_SCOPE/not_campus | OUT_OF_SCOPE/not_campus |  |  |
| m3_practice.csv | D09 | 1 | clarify | FEES/info | FEES/info |  |  |
| m3_practice.csv | D10 | 1 | answer | STUDENT_SUPPORT/info | STUDENT_SUPPORT/info |  |  |
| m3_practice.csv | D11 | 1 | answer | HOSTEL/needs_human | HOSTEL/info | yes |  |
| m3_practice.csv | D12 | 1 | handoff | ACADEMICS/needs_human | ACADEMICS/needs_human |  |  |
| m3_practice.csv | D13 | 1 | answer | CAMPUS_SERVICES/info | CAMPUS_SERVICES/info |  |  |
| m3_practice.csv | D14 | 1 | not_found | ACADEMICS/info | ACADEMICS/info |  |  |
| m3_practice.csv | D15 | 1 | chitchat | OUT_OF_SCOPE/chitchat | OUT_OF_SCOPE/chitchat |  |  |

## Checks

- F25_report: True
- F26_report: True
- Q23_not_campus: True
- other_rows_with_report_true: []
- rows_changed: ['Q23 t1', 'F16 t1', 'F23 t1', 'F26 t1', 'D02 t1', 'D11 t1']
