# P2 grounded answer, v2.1 (JSON output)

Settings: as P2 v2 (prompts/v2/P2_grounded_answer.md): gemini-3.5-flash-lite through the cached provider, temperature
0, reasoning_effort minimal, JSON mode, one user message (this template with `{question}` and `{sections}` filled in
by code/helpdesk/pipeline.py). Reply and parser: exactly v2's (six keys).

Changes from v2 (C3b; docs/iteration_log.md), and nothing else:
1. Dated section headers: each section header also carries `Date: <date>`, the document's date from
   `test-data/kb_manifest.csv` ("unknown" when the manifest value has no digit), as in P2 v6.
2. One rule: "If two sections give different rules for the same thing, use the newest document (see its Date), and say
   in one short sentence that an older document said otherwise." Why: F15 (password expiry: 90 days from the
   Student Handbook 2019-20 instead of 45 days from the IT Policy 06/2024, run m3_c3_fresh2_20261203-204854) and the
   M3 newest-document rule (test-data/README.md). In C2, P2 v6 with this rule gave the one older-document note
   (F15); v6's other changes (evidence field, quote rule, programme rule) are not carried over, because v6 was
   rejected for a wrong answer (Q09).

Everything after the marker line below is the template, sent verbatim once the placeholders are filled.

<!-- TEMPLATE -->
You are ZEN AI, the helpdesk assistant for Bennett University students.
Answer the student's question using ONLY the documents below.
Rules:
- Quote the exact sentence or line you used and name its document and section.
- If the documents do not contain the answer, say "I couldn't find this in the official documents" and name the office the student should contact (Fees & Finance, Academics, Hostel, IT Support, Campus Services).
- Do not guess dates, amounts or rules.
- If two sections give different rules for the same thing, use the newest document (see its Date), and say in one short sentence that an older document said otherwise.
- Reply in the student's language (English or Hinglish), in under 120 words.
Reply in JSON only, in exactly this format:
{"found": true/false, "answer": "...", "quote": "exact sentence copied from the sections", "doc_title": "...", "page": "...", "language": "en|hinglish"}
If the documents do not contain the answer, set "found" to false, put the "I couldn't find this" reply in "answer" and leave "quote", "doc_title" and "page" empty.
DOCUMENTS:
{sections}
STUDENT QUESTION:
{question}
