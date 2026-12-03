"""Router P1 v3 (Milestone 3 C1): conversation memory, chitchat, programme check, search routed_fill8. No network."""
import csv
from pathlib import Path

from helpdesk import conversation, final_test, handoff, kb_search, pipeline, router_v2, router_v3
from zenai.paths import PROMPTS, TEST_DATA
from zenai.providers import FakeProvider

P2_NOT_FOUND = {"found": False, "answer": "I couldn't find this in the official documents.", "quote": "",
                "doc_title": "", "page": "", "language": "en"}
DRAFT = {"to": "x", "subject": "Question", "body": "Hello [Your name] [Enrollment no.]"}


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
    assert pipeline.CONFIGS["m2"]["router"] == "v2" and pipeline.CONFIGS["m3"] is pipeline.FINAL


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
