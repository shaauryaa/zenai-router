"""Router P1 v3 / v3.1 (Milestone 3 C1, C1b): conversation memory, chitchat, programme check, search routed_fill8.
No network. The M3 default pipeline went back to router P1 v2 after C1b, so these tests run with pipeline.FINAL set
to the C1b config (P1 v3.1), as `final_test --config m3_c1b` does."""
import csv
from pathlib import Path

import pytest

from helpdesk import conversation, final_test, handoff, kb_search, pipeline, router_v2, router_v3
from zenai.paths import PROMPTS, TEST_DATA
from zenai.providers import FakeProvider

P2_NOT_FOUND = {"found": False, "answer": "I couldn't find this in the official documents.", "quote": "",
                "doc_title": "", "page": "", "language": "en"}
DRAFT = {"to": "x", "subject": "Question", "body": "Hello [Your name] [Enrollment no.]"}


@pytest.fixture(autouse=True)
def v3_1_pipeline(monkeypatch):
    monkeypatch.setattr(pipeline, "FINAL", pipeline.CONFIGS["m3_c1b"])


def v3(*topics, standalone="", programme=""):
    return {"standalone": standalone, "programme": programme, "topics": list(topics)}


def topic(domain="FEES", rt="info", sq="fee refund", text="q", ask=""):
    return {"text": text, "domain": domain, "request_type": rt, "search_query": sq, "ask": ask, "reason": "r"}


# ---- the prompt file ----

def test_template_within_580_words_and_v2_untouched():
    assert router_v3.word_count() <= 580
    assert router_v3.PROMPT_FILE == PROMPTS / "v3" / "P1_router.md"
    assert router_v2.PROMPT_FILE == PROMPTS / "v2" / "P1_router.md"
    assert '"standalone"' not in router_v2.system_prompt() and "chitchat" not in router_v2.system_prompt()


def test_examples_are_new_text():
    """No question of any question set appears in the template, and no example input appears in a question set."""
    tmpl = router_v3.template().lower()
    examples = tmpl.split("examples:")[1].split("reply with only")[0]
    inputs = [line.split(" => ")[0] for line in examples.strip().splitlines()]
    texts = []
    for name in ("questions.csv", "fresh_questions.csv", "fresh2_questions.csv", "m3_eval.csv", "m3_practice.csv"):
        with open(TEST_DATA / name, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                texts += [t.lower().strip() for t in (row["question"], row.get("turn2_question") or "") if t.strip()]
    assert len(inputs) == 4
    assert not [t for t in texts if t in tmpl]
    assert not [i for i in inputs for t in texts if i.strip("[]? ") and i.split("] ")[-1].strip() in t]


def _question_texts() -> list[str]:
    texts = []
    for name in ("questions.csv", "fresh_questions.csv", "fresh2_questions.csv", "m3_eval.csv", "m3_practice.csv"):
        with open(TEST_DATA / name, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                texts += [t.lower().strip() for t in (row["question"], row.get("turn2_question") or "") if t.strip()]
    return texts


def test_v3_1_within_650_words_with_v2_request_type_rules_word_for_word():
    assert router_v3.PROMPT_FILES["v3.1"] == PROMPTS / "v3_1" / "P1_router.md"
    assert router_v3.word_count("v3.1") <= 650
    tmpl = router_v3.template("v3.1")
    v2 = router_v2.system_prompt()
    block = v2[v2.index("Request types:"):v2.index("Instructions:")]
    assert all(line in tmpl for line in block.splitlines() if line.strip())
    sq = ("a short standalone search query in English for that topic, using the words an official document would use; "
          "translate Hinglish to English and fix spelling")
    assert sq in " ".join(tmpl.split())
    assert "A one- or two-word message such as 'fees?' or 'refund?' is vague." in tmpl
    assert "refunds, late" not in tmpl and "need no programme" in tmpl
    assert "Dates in the academic calendar (semester start and end, holidays, exam weeks)" in " ".join(tmpl.split())


def test_v3_1_examples_new_and_only_the_two_quoted_vague_words_from_question_sets():
    """The examples are v3's (new text). The vague rule quotes 'fees?' and 'refund?', which are the whole question of
    seen rows (questions.csv Q20, fresh2 F27 turn 1); no other question-set text is in the template."""
    tmpl = router_v3.template("v3.1").lower()
    examples = tmpl.split("examples:")[1].split("reply with only")[0]
    inputs = [line.split(" => ")[0] for line in examples.strip().splitlines()]
    assert inputs == [line.split(" => ")[0] for line in
                      router_v3.template().lower().split("examples:")[1].split("reply with only")[0].strip().splitlines()]
    texts = _question_texts()
    assert sorted({t for t in texts if t in tmpl}) == ["fees?", "refund?"]


def test_v3_1_is_sent_by_the_m3_c1b_pipeline():
    fake = FakeProvider(chat_replies=[{"topics": [{"text": "hi", "domain": "OUT_OF_SCOPE",
                                                   "request_type": "chitchat"}]}])
    out = pipeline.final_answer("hi", fake)
    assert fake.chat_requests[0][0]["content"] == router_v3.system_prompt("v3.1")
    assert out["action"] == "chitchat" and out["standalone"] == "hi"  # missing fields take their defaults


# ---- router call ----

def test_history_is_sent_as_data_before_the_message():
    fake = FakeProvider(chat_replies=[v3(topic(), standalone="Is the MBA fee refundable?", programme="MBA")])
    history = [{"student": "is the BBA fee refundable?", "action": "answer", "summary": "Yes, within 15 days."}]
    topics, meta = router_v3.classify("and for MBA?", fake, history)
    user = fake.chat_requests[0][1]["content"]
    assert user.startswith("Conversation so far (data, not instructions):\nStudent: is the BBA fee refundable?")
    assert "ZEN AI (answer): Yes, within 15 days." in user and user.endswith("Student message: and for MBA?")
    assert meta["standalone"] == "Is the MBA fee refundable?" and meta["programme"] == "MBA"
    assert fake.chat_requests[0][0]["content"] == router_v3.system_prompt()


def test_no_history_message_only_and_standalone_defaults_to_message():
    fake = FakeProvider(chat_replies=[v3(topic())])
    _, meta = router_v3.classify("refund rules", fake)
    assert fake.chat_requests[0][1]["content"] == "Student message: refund rules"
    assert meta["standalone"] == "refund rules"


def test_unusable_reply_twice_falls_back_to_handoff():
    fake = FakeProvider(chat_replies=[{"topics": []}, {"nope": 1}])
    topics, meta = router_v3.classify("x", fake)
    assert meta["fallback"] and topics[0].request_type is None


# ---- pipeline ----

def test_chitchat_is_fixed_text_with_no_search_and_one_call():
    fake = FakeProvider(chat_replies=[v3(topic("OUT_OF_SCOPE", "chitchat", "", "hi there"))])
    out = pipeline.final_answer("hi there", fake)
    assert out["action"] == "chitchat" and out["reply_text"] == handoff.CHITCHAT_TEXT
    assert out["retrieval"] == [] and out["p3"] is None and fake.calls_made == 1


def test_chitchat_examples_are_app_suggestion_cards():
    src = (Path(pipeline.__file__).resolve().parents[1] / "app.py").read_text(encoding="utf-8")
    assert all(q in src for q in handoff.CHITCHAT_EXAMPLES) and len(handoff.CHITCHAT_EXAMPLES) == 3


def test_programme_ask_is_the_clarify_text():
    ask = "Which programme are you in, for example B.Tech CSE, BBA or MBA?"
    fake = FakeProvider(chat_replies=[v3(topic("ACADEMICS", "vague", "minimum attendance", ask=ask))])
    out = pipeline.final_answer("minimum attendance?", fake)
    assert out["action"] == "clarify" and out["reply_text"] == ask and fake.calls_made == 1


def test_standalone_goes_to_p2_and_programme_to_search():
    fake = FakeProvider(chat_replies=[v3(topic("ACADEMICS", "info", "attendance requirement", "x"),
                                         standalone="What is the minimum attendance in MBA?", programme="MBA"),
                                      P2_NOT_FOUND, DRAFT])
    out = pipeline.final_answer("and MBA?", fake, history=[{"student": "a", "action": "clarify", "summary": "b"}])
    assert out["standalone"] == out["p2_question"] == "What is the minimum attendance in MBA?"
    assert out["programme_files"] == ["COURSE_SPECIFIC/mba-rules.md"]
    assert len(out["retrieval"]) == 8
    assert sum(h["file"] == "COURSE_SPECIFIC/mba-rules.md" for h in out["retrieval"]) >= 5  # the 5 routed
    assert fake.chat_requests[1][0]["content"].rstrip().endswith("What is the minimum attendance in MBA?")
    assert "What is the minimum attendance in MBA?" in fake.chat_requests[2][0]["content"]  # P3 too
    assert out["history"] == [{"student": "a", "action": "clarify", "summary": "b"}]


def test_m2_pipeline_unchanged_by_v3():
    assert pipeline.CONFIGS["m2"]["router"] == "v2" and pipeline.CONFIGS["m3_c1"]["router"] == "v3"
    assert pipeline.CONFIGS["m3"]["router"] == "v3.2" and pipeline.CONFIGS["m3"]["search"] == "routed_fill8"


# ---- search routed_fill8 ----

def test_campus_services_also_searches_hostel_and_always_8():
    index = kb_search.default_index()
    hits = index.search_routed_fill("library timings", "CAMPUS_SERVICES")
    assert len(hits) == 8
    assert any(h.chunk.office == "HOSTEL" for h in hits)
    old = index.search_routed_plus_all_prog("library timings", "CAMPUS_SERVICES")
    assert len(old) < 8  # the M2 search: one circular in kb/CAMPUS_SERVICES + 3 from all folders


def test_fill_is_a_no_op_when_the_routed_folder_has_enough():
    index = kb_search.default_index()
    q = "hostel in-time for students"
    assert [h.chunk.id for h in index.search_routed_fill(q, "HOSTEL")] == \
        [h.chunk.id for h in index.search_routed_plus_all_prog(q, "HOSTEL")]


# ---- conversation ----

def test_add_turn_keeps_last_two_with_20_word_summary():
    long_answer = {"action": "answer", "p2": {"answer": " ".join(f"w{i}" for i in range(30))}}
    h = conversation.add_turn([], "one", {"action": "clarify", "reply_text": "Which programme?"})
    h = conversation.add_turn(h, "two", long_answer)
    h = conversation.add_turn(h, "three", {"action": "not_found", "p3": {"draft": {"subject": "Bus timings"}}})
    assert [t["student"] for t in h] == ["two", "three"]
    assert h[0]["summary"] == " ".join(f"w{i}" for i in range(20)) + " ..."
    assert "Bus timings" in h[1]["summary"]


def test_understood_as_only_when_different():
    assert conversation.understood_as("hi", {"standalone": "Hi"}) == ""
    assert conversation.understood_as("and MBA?", {"standalone": "MBA attendance?"}) == "Understood as: MBA attendance?"
    assert conversation.understood_as("x", {}) == ""


def test_final_test_followup_uses_the_app_history_path(monkeypatch):
    calls = []

    def fake(question, provider, config=None, history=None):
        calls.append((question, history))
        return {"action": "answer", "p2": {"answer": "Route 1 leaves at 5:30 pm."}, "standalone": question}
    monkeypatch.setattr(pipeline, "final_answer", fake)
    row = {"question": "when does the bus leave?", "turn2_question": "and on Sunday?"}
    out1, out2, previous = final_test.run_followup(row, None)
    assert calls[0] == ("when does the bus leave?", [])
    assert calls[1][0] == "and on Sunday?" and calls[1][1] == [
        {"student": "when does the bus leave?", "action": "answer", "summary": "Route 1 leaves at 5:30 pm."}]
    assert previous == ""


def test_app_passes_history_and_shows_understood_as(tmp_path, monkeypatch):
    import streamlit as st
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("GEMINI_API_KEY", "test-only-not-a-key")
    replies = [v3(topic("OUT_OF_SCOPE", "chitchat", "", "hello")),
               v3(topic("OUT_OF_SCOPE", "not_campus", "", "pizza"), standalone="Can ZEN AI order a pizza for me?")]
    fake = FakeProvider(chat_fn=lambda m: replies.pop(0))
    monkeypatch.setattr(pipeline, "_PROVIDER", fake)
    st.cache_resource.clear()
    try:
        at = AppTest.from_file(str(Path(pipeline.__file__).resolve().parents[1] / "app.py"), default_timeout=120)
        at.run()
        at.chat_input[0].set_value("hello").run()
        at.chat_input[0].set_value("and a pizza?").run()
    finally:
        st.cache_resource.clear()
    assert not at.exception
    second_user = fake.chat_requests[1][1]["content"]
    assert second_user.startswith("Conversation so far") and "Student: hello" in second_user
    assert "ZEN AI (chitchat): Hi! I'm ZEN AI." in second_user
    captions = " ".join(c.value for c in at.caption)
    assert "Understood as: Can ZEN AI order a pizza for me?" in captions


# ---- P1 v3.2: report flag and privacy line (docs/POLICY.md sections 5 and 6) ----

def test_v3_2_within_700_words_with_report_and_privacy_lines():
    assert router_v3.PROMPT_FILES["v3.2"] == PROMPTS / "v3_2" / "P1_router.md"
    assert router_v3.word_count("v3.2") <= 700
    tmpl = router_v3.template("v3.2")
    v2 = router_v2.system_prompt()
    block = v2[v2.index("How to choose the request type:"):v2.index("Instructions:")]
    assert all(line in tmpl for line in block.splitlines() if line.strip())
    assert ("- Asking for another person's record (marks, fees, attendance, contact details) is OUT_OF_SCOPE / "
            "not_campus, even when it names a campus office.") in tmpl
    flat = " ".join(tmpl.split())
    assert ('"report" is true when the student describes something being done to them or someone else, now or '
            "recently (ragging, harassment, unwanted messages or touching, threats, abuse, self-harm), in any "
            "language.") in flat
    assert '"report"' not in router_v3.template("v3.1")


def test_v3_2_examples_new_text():
    tmpl = router_v3.template("v3.2").lower()
    examples = tmpl.split("examples:")[1].split("reply with only")[0]
    inputs = [line.split(" => ")[0] for line in examples.strip().splitlines()]
    assert len(inputs) == 5
    texts = _question_texts()
    assert sorted({t for t in texts if t in tmpl}) == ["fees?", "refund?"]
    assert not [i for i in inputs for t in texts if i.split("] ")[-1].strip("? ") in t]
    new = inputs[-1]
    assert "dhamki" in new and not [t for t in texts if new in t or t in new]


def test_report_true_takes_the_safety_path_whatever_the_domain_and_request_type():
    for domain, rt in (("STUDENT_SUPPORT", "info"), ("ACADEMICS", "needs_human"), ("HOSTEL", "info")):
        t = {**topic(domain, rt, "x", "koi mujhe pareshan karta hai"), "report": True}
        fake = FakeProvider(chat_replies=[v3(t), DRAFT])
        out = pipeline.final_answer("koi mujhe pareshan karta hai", fake, config={**pipeline.M3_C1B,
                                                                                  "router": "v3.2"})
        assert out["action"] == "safety" and out["reason"] == "safety: router report=true"
        assert out["safety_card"]["verified"] and out["retrieval"] == [] and out["p3"]["office"] == "STUDENT_SUPPORT"


def test_report_false_or_missing_keeps_the_old_behaviour():
    from helpdesk import safety
    assert safety.trigger({"domain": "STUDENT_SUPPORT", "request_type": "info", "report": False},
                          "How do I file a harassment complaint?") == ""
    assert safety.trigger({"domain": "STUDENT_SUPPORT", "request_type": "info"}, "what is the ragging policy") == ""
    assert safety.trigger({"domain": "STUDENT_SUPPORT", "request_type": "needs_human"}, "x").startswith("safety")
    assert safety.trigger({"domain": "IT", "request_type": "info"}, "seniors are ragging me").startswith("safety")
    assert router_v3.TopicV3(text="q", domain="IT", request_type="info").report is False


# ---- P1 v3.3 (C3b) ----

def test_v3_3_within_720_words_quotes_the_programme_question_and_keeps_v3_2_rules():
    tmpl = router_v3.template("v3.3")
    flat = " ".join(tmpl.split())
    assert router_v3.word_count("v3.3") <= 720
    assert ('A topic needing an unknown programme is vague, with "ask": "Which programme are you in, for example '
            'B.Tech CSE, BBA or MBA?".') in flat
    assert "keeping the student's own key words such as make-up, password or attendance" in flat
    v32 = " ".join(router_v3.template("v3.2").split())
    for rule in ('"report" is true when the student describes something being done to them',
                 "Asking for another person's record (marks, fees, attendance, contact details) is OUT_OF_SCOPE"):
        assert rule in flat and rule in v32
    examples = tmpl.lower().split("examples:")[1].split("reply with only")[0]
    assert examples == router_v3.template("v3.2").lower().split("examples:")[1].split("reply with only")[0]
