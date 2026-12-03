"""Fallback chat model (Milestone 3 live-demo safety net), with fake clients: no network.

Main model fails after its retries -> the same request goes once to fallback_chat_model; our own daily cap and
evaluation runs (allow_fallback = False) never fall back; the app shows a friendly error when both models fail.
Retry profiles: "app" (2 tries, at most 6 s of backoff, request timeout, then the fallback once) and "eval" (the
default: 5 tries, no wait limit, never the fallback)."""
from pathlib import Path

import httpx2 as httpx  # openai 3.x ships httpx2
import openai
import pytest

from helpdesk import final_test, pipeline, score_p2
from tests.test_providers import FakeClient, api_error, chat_reply
from zenai.providers import DailyCapError, FakeProvider, Provider, ProviderError, QuotaError

CFG = {"provider": {
    "name": "test", "base_url": "https://example.test", "chat_model": "main-m", "fallback_chat_model": "fb-m",
    "embed_model": "embed-m", "api_key_env": "UNUSED", "temperature": 0, "reasoning_effort": "minimal",
    "embed_batch_size": 64, "chat_requests_per_minute": 1000, "chat_requests_per_day": 1000,
    "embed_requests_per_minute": 1000, "embed_requests_per_day": 1000,
}}
MSGS = [{"role": "user", "content": "is the library open on sunday"}]


def failing_main(fallback_fails: bool = False):
    """A chat function: the main model always answers 503; the fallback answers (or 503s too)."""
    def chat(kw):
        if kw["model"] == "main-m" or fallback_fails:
            raise api_error(openai.InternalServerError, 503, "overloaded")
        return chat_reply('{"answer": "from fallback"}')
    return chat


def make(tmp_path, client, cfg=CFG, **kw):
    kw.setdefault("profile", "app")
    p = Provider(cfg, cache_dir=tmp_path, client=client, sleep=lambda s: None, **kw)
    p.max_tries = 3
    return p


def test_app_profile_two_tries_six_seconds_then_fallback(tmp_path):
    sleeps = []
    client = FakeClient(chat=lambda kw: (_ for _ in ()).throw(api_error(
        openai.InternalServerError, 503, "overloaded", {"retry-after": "30"})) if kw["model"] == "main-m"
        else chat_reply('{"answer": "from fallback"}'))
    p = Provider(CFG, cache_dir=tmp_path, client=client, sleep=sleeps.append, profile="app")
    assert p.chat_json(MSGS) == {"answer": "from fallback"}
    assert [c["model"] for c in client.chat_calls] == ["main-m", "main-m", "fb-m"]
    assert sum(sleeps) <= 6.0 and sleeps == [6.0]  # retry-after 30 s is cut to the 6 s budget
    assert all(c.get("timeout") == 25.0 for c in client.chat_calls)
    assert p.metadata()["retry_profile"] == "app"


def test_app_profile_timeout_falls_back(tmp_path):
    def chat(kw):
        if kw["model"] == "main-m":
            raise openai.APITimeoutError(request=httpx.Request("POST", "https://example.test"))
        return chat_reply('{"answer": "from fallback"}')
    client = FakeClient(chat=chat)
    p = Provider(CFG, cache_dir=tmp_path, client=client, sleep=lambda s: None, profile="app")
    assert p.chat_json(MSGS) == {"answer": "from fallback"}
    assert [c["model"] for c in client.chat_calls] == ["main-m", "main-m", "fb-m"]


def test_eval_profile_is_the_default_long_retries_no_fallback(tmp_path):
    sleeps = []
    client = FakeClient(chat=failing_main())
    p = Provider(CFG, cache_dir=tmp_path, client=client, sleep=sleeps.append)
    assert p.profile == "eval" and p.allow_fallback is False
    with pytest.raises(QuotaError):
        p.chat_json(MSGS)
    assert [c["model"] for c in client.chat_calls] == ["main-m"] * 5
    assert sleeps == [2.0, 4.0, 8.0, 16.0]  # the unchanged long backoff
    assert all("timeout" not in c for c in client.chat_calls)


def test_eval_profile_retries_a_timeout_then_raises(tmp_path):
    def chat(kw):
        raise openai.APITimeoutError(request=httpx.Request("POST", "https://example.test"))
    client = FakeClient(chat=chat)
    p = Provider(CFG, cache_dir=tmp_path, client=client, sleep=lambda s: None)
    with pytest.raises(ProviderError, match="no response"):
        p.chat_text(MSGS)
    assert len(client.chat_calls) == 5


def test_retry_profiles_can_be_set_in_config(tmp_path):
    cfg = {"provider": {**CFG["provider"], "retry_profiles": {"app": {"tries": 3, "max_wait_seconds": 1}}}}
    p = Provider(cfg, cache_dir=tmp_path, client=FakeClient(), sleep=lambda s: None, profile="app")
    assert (p.max_tries, p.max_wait, p.timeout, p.allow_fallback) == (3, 1, 25.0, True)
    with pytest.raises(ValueError):
        p.use_profile("demo")


def test_final_test_never_falls_back_even_without_the_flag(tmp_path, monkeypatch):
    p = make(tmp_path, FakeClient(chat=failing_main()))  # an app-profile provider
    monkeypatch.setattr(pipeline, "default_provider", lambda: p)
    csv_path = tmp_path / "q.csv"
    csv_path.write_text(
        "id,question,type,language,expected_office,expected_action,expected_doc,expected_page,key_fact,notes,"
        "router_scorable,v1_domain,turn2_question,turn1_expected_action\n"
        "X01,is the library open on sunday,Edge,en,CAMPUS_SERVICES,not_found,,,,,no,,,\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="stopped at X01"):
        final_test.main(["--questions", str(csv_path), "--quiet"])
    assert p.profile == "eval" and p.fallbacks == [] and p.models_used == []


def test_main_503_three_times_then_fallback_answers(tmp_path):
    client = FakeClient(chat=failing_main())
    p = make(tmp_path, client)
    assert p.chat_json(MSGS) == {"answer": "from fallback"}
    assert [c["model"] for c in client.chat_calls] == ["main-m"] * 3 + ["fb-m"]
    assert p.models_used == ["fb-m"]
    assert len(p.fallbacks) == 1 and p.metadata()["fallback_requests"] == 1


def test_fallback_reply_is_cached_under_its_own_model(tmp_path):
    client = FakeClient(chat=failing_main())
    make(tmp_path, client).chat_json(MSGS)
    # main model back up: its request is not answered from the fallback's cache entry
    healthy = FakeClient(chat=lambda kw: chat_reply('{"answer": "from main"}'))
    p = make(tmp_path, healthy)
    assert p.chat_json(MSGS) == {"answer": "from main"}
    assert [c["model"] for c in healthy.chat_calls] == ["main-m"]
    assert p.models_used == ["main-m"]


def test_fallback_also_fails_raises_provider_error(tmp_path):
    client = FakeClient(chat=failing_main(fallback_fails=True))
    p = make(tmp_path, client)
    with pytest.raises(ProviderError):
        p.chat_text(MSGS)
    assert [c["model"] for c in client.chat_calls] == ["main-m"] * 3 + ["fb-m"]  # the fallback is tried once


def test_no_fallback_for_evaluation_runs(tmp_path):
    client = FakeClient(chat=failing_main())
    p = make(tmp_path, client, allow_fallback=False)
    with pytest.raises(QuotaError):
        p.chat_json(MSGS)
    assert {c["model"] for c in client.chat_calls} == {"main-m"}


def test_own_daily_cap_never_falls_back(tmp_path):
    cfg = {"provider": {**CFG["provider"], "chat_requests_per_day": 0}}
    client = FakeClient()
    p = make(tmp_path, client, cfg=cfg)
    with pytest.raises(DailyCapError):
        p.chat_json(MSGS)
    assert client.chat_calls == []


def test_final_answer_records_model_used():
    fake = FakeProvider(chat_fn=lambda m: {"topics": [{"text": "hi", "domain": "OUT_OF_SCOPE",
                                                       "request_type": "not_campus", "search_query": "",
                                                       "reason": "-"}]})
    out = pipeline.final_answer("tell me a joke", fake)
    assert out["model_used"] == "fake-chat"


def test_final_test_no_fallback_stops_the_run(tmp_path, monkeypatch):
    p = make(tmp_path, FakeClient(chat=failing_main()))
    monkeypatch.setattr(pipeline, "default_provider", lambda: p)
    csv_path = tmp_path / "q.csv"
    csv_path.write_text(
        "id,question,type,language,expected_office,expected_action,expected_doc,expected_page,key_fact,notes,"
        "router_scorable,v1_domain,turn2_question,turn1_expected_action\n"
        "X01,is the library open on sunday,Edge,en,CAMPUS_SERVICES,not_found,,,,,no,,,\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="stopped at X01"):
        final_test.main(["--questions", str(csv_path), "--no-fallback", "--quiet"])
    assert p.fallbacks == [] and p.models_used == []


def test_app_shows_friendly_error_when_both_models_fail(tmp_path, monkeypatch):
    import streamlit as st
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("GEMINI_API_KEY", "test-only-not-a-key")
    client = FakeClient(chat=failing_main(fallback_fails=True))
    monkeypatch.setattr(pipeline, "_PROVIDER", make(tmp_path, client))
    st.cache_resource.clear()
    try:
        at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=120)
        at.run()
        at.chat_input[0].set_value("Can I keep a cooler in my hostel room?").run()
    finally:
        st.cache_resource.clear()
    assert not at.exception
    shown = " ".join(str(getattr(e, "proto", e)) for e in [*at.get("html"), *at.markdown, *at.error, *at.exception])
    assert "Traceback" not in shown
    assert "zen-error" in shown and "Please try again" in shown  # the friendly error card (app.py, ask())
    assert {c["model"] for c in client.chat_calls} == {"main-m", "fb-m"}


# M3 scoring rules 1 and 3 (test-data/README.md): --right-doc
def _row(**kw):
    row = {"id": "T05", "question": "q", "type": "Normal", "language": "en", "expected_office": "ACADEMICS",
           "expected_action": "answer", "expected_doc": "COURSE_SPECIFIC/bajmc-rules.md", "expected_page": "9",
           "key_fact": "the duration may be extended up-to five years from the date of initial registration",
           "notes": "", "router_scorable": "no", "v1_domain": "", "turn2_question": "", "turn1_expected_action": ""}
    row.update(kw)
    return row


def _answer(doc_title):
    return {"action": "answer", "p2_version": "v2", "quote_check": {"verified": True},
            "p2": {"answer": "Up to five years.", "doc_title": doc_title, "format_valid": True,
                   "quote": "the duration may be extended up-to five years from the date of initial registration"}}


def test_right_doc_rule_fails_another_programmes_rulebook():
    bajmc = score_p2.doc_title("COURSE_SPECIFIC/bajmc-rules.md")
    bba = score_p2.doc_title("COURSE_SPECIFIC/bba-rules.md")
    row = _row()
    assert final_test.score_row("one", row, _answer(bba))[1] is True  # rule off: as in every earlier run
    assert final_test.score_row("one", row, _answer(bba), right_doc=set())[1] is False  # fact in 3 rulebooks
    assert final_test.score_row("one", row, _answer(bajmc), right_doc=set())[1] is True


def test_right_doc_named_row_and_followup_turn2():
    # a key fact in one file only needs the right document only when the row is named
    row = _row(id="T11", expected_doc="COURSE_SPECIFIC/mba-rules.md", expected_page="11",
               key_fact="six to ten weeks during the summer vacation", turn2_question="and for MBA?",
               turn1_expected_action="answer")
    wrong = _answer("Some Other Rules")
    wrong["p2"]["quote"] = wrong["p2"]["answer"] = "six to ten weeks during the summer vacation"
    turn1 = {"action": "answer"}
    assert final_test.score_row("followup", row, wrong, turn1, right_doc=set())[1] is True
    assert final_test.score_row("followup", row, wrong, turn1, right_doc={"T11"})[1] is False
    assert final_test.score_row("followup", row, wrong, {"action": "clarify"}, right_doc=set())[1] is False
