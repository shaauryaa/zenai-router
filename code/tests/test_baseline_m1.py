"""Milestone 1 baseline runner (helpdesk/baseline_m1.py): one prompt, BM25 top 5, plain text. No network."""
import json

from helpdesk import baseline_m1, kb_search, pipeline
from zenai.providers import FakeProvider


def test_template_is_p2_v1_word_for_word():
    assert baseline_m1.load_template() == pipeline.load_template("v1")


def test_one_call_no_router_bm25_top5_whole_kb():
    fake = FakeProvider(text_replies=["Breakfast is from 7:00 am to 9:30 am."])
    q = "mess mein breakfast kitne baje tak milta hai?"
    out = baseline_m1.baseline_answer(q, fake)
    assert fake.chat_requests == []  # no router (JSON) call
    assert len(fake.text_requests) == 1 and out["llm_calls"] == 1
    hits = kb_search.search(q, k=5)
    assert [r["id"] for r in out["retrieval"]] == [h.chunk.id for h in hits]
    prompt = fake.text_requests[0][0]["content"]
    assert prompt == pipeline.fill(pipeline.load_template("v1"), q, pipeline.format_sections(hits))
    assert out["reply"] == "Breakfast is from 7:00 am to 9:30 am." and out["model_used"] == "fake-chat"


def test_followup_sends_turn2_alone_and_two_questions_whole():
    assert baseline_m1.message_for({"question": "turn one", "turn2_question": "and for MBA?"})[0] == "and for MBA?"
    assert baseline_m1.message_for({"question": "A? Also B?", "turn2_question": ""})[0] == "A? Also B?"


def test_run_saves_outputs_with_no_fallback(tmp_path, monkeypatch):
    fake = FakeProvider(text_fn=lambda m: "reply")
    fake.allow_fallback = True
    monkeypatch.setattr(pipeline, "default_provider", lambda: fake)
    monkeypatch.setattr(baseline_m1, "RUNS", tmp_path)
    csv_path = tmp_path / "q.csv"
    csv_path.write_text("id,question,expected_action,key_fact,turn2_question\n"
                        "X01,first question,answer,,and for MBA?\n", encoding="utf-8")
    baseline_m1.main(["--questions", str(csv_path), "--name", "t", "--no-fallback", "--quiet"])
    assert fake.allow_fallback is False
    [folder] = [p for p in tmp_path.iterdir() if p.is_dir()]
    rec = json.loads((folder / "outputs.jsonl").read_text(encoding="utf-8"))
    assert rec["message"] == "and for MBA?" and rec["reply"] == "reply"
    meta = json.loads((folder / "run_meta.json").read_text(encoding="utf-8"))
    assert meta["template_identical_to_p2_v1"] is True and meta["no_fallback"] is True
