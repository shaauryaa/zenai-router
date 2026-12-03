"""Router P1 v3 (Milestone 3): prompts/v3/P1_router.md, and P1 v3.1 (prompts/v3_1/P1_router.md: same code, another
template, version="v3.1"), and P1 v3.2 (prompts/v3_2/P1_router.md, version="v3.2": adds the per-topic boolean
"report", an incident report -> safety path in helpdesk/safety.py). P1 v2 (helpdesk/router_v2.py) is unchanged.

Same call pattern as v2: system prompt + user message, JSON mode, one retry with the error on an unusable reply,
then a fallback topic with domain and request_type None (-> handoff). The user message is
`Student message: <message>`, preceded by the last 2 turns (helpdesk/conversation.history_text) when there are any.
New in the reply: message-level "standalone" (the message rewritten as one self-contained question) and "programme",
request type "chitchat", and "ask" per topic (the clarify question when a programme is needed). Provider errors
(quota, network) are raised.
"""
from __future__ import annotations

import hashlib
import json
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, model_validator

from helpdesk.conversation import history_text
from zenai.paths import PROMPTS
from zenai.providers import JSONParseError

TEMPLATE_MARKER = "<!-- TEMPLATE -->"
PROMPT_FILE = PROMPTS / "v3" / "P1_router.md"
PROMPT_FILES = {"v3": PROMPT_FILE, "v3.1": PROMPTS / "v3_1" / "P1_router.md",
                "v3.2": PROMPTS / "v3_2" / "P1_router.md",
                "v3.3": PROMPTS / "v3_3" / "P1_router.md"}  # same code, four templates

DomainV3 = Literal["IT", "FEES", "ACADEMICS", "HOSTEL", "CAMPUS_SERVICES", "STUDENT_SUPPORT", "OUT_OF_SCOPE"]
RequestTypeV3 = Literal["info", "needs_human", "vague", "not_campus", "chitchat"]


class TopicV3(BaseModel):
    text: str = Field(min_length=1)
    domain: DomainV3 | None
    request_type: RequestTypeV3 | None
    search_query: str = ""
    ask: str = ""
    report: bool = False  # P1 v3.2: the student describes an incident (docs/POLICY.md section 5); v3 / v3.1 never set it
    reason: str = ""


class ReplyV3(BaseModel):
    standalone: str = ""
    programme: str = ""
    topics: list[TopicV3] = Field(min_length=1)

    @model_validator(mode="after")
    def labels_present(self):
        for t in self.topics:
            if t.domain is None or t.request_type is None:
                raise ValueError("every topic needs a domain and a request_type")
        return self


def template(version: str = "v3") -> str:
    path = PROMPT_FILES[version]
    text = path.read_text(encoding="utf-8")
    if TEMPLATE_MARKER not in text:
        raise ValueError(f"{path} has no {TEMPLATE_MARKER} line")
    return text.split(TEMPLATE_MARKER, 1)[1].strip()


def system_prompt(version: str = "v3") -> str:
    return template(version) + "\n"


def word_count(version: str = "v3") -> int:
    return len(template(version).split())


def file_sha256(version: str = "v3") -> str:
    return hashlib.sha256(PROMPT_FILES[version].read_bytes()).hexdigest()


def user_message(message: str, history: list[dict] | None = None) -> str:
    past = history_text(history)
    return (past + "\n\n" if past else "") + f"Student message: {message}"


def _messages(message: str, history: list[dict] | None, version: str = "v3") -> list[dict]:
    return [{"role": "system", "content": system_prompt(version)},
            {"role": "user", "content": user_message(message, history)}]


def _parse(provider, messages: list[dict]) -> tuple[ReplyV3 | None, str, str]:
    try:
        reply = provider.chat_json(messages)
    except JSONParseError as e:
        return None, e.raw, str(e)
    raw = json.dumps(reply, ensure_ascii=False)
    try:
        return ReplyV3.model_validate(reply), raw, ""
    except ValidationError as e:
        return None, raw, str(e).splitlines()[0]


def classify(message: str, provider, history: list[dict] | None = None,
             version: str = "v3") -> tuple[list[TopicV3], dict]:
    """Split and label a message with P1 v3 (or v3.1). meta holds attempts, fallback, "standalone" (the message itself when P1
    gave none) and "programme". On two unusable replies: one unlabelled topic (-> handoff)."""
    messages = _messages(message, history, version)
    reply, raw, error = _parse(provider, messages)
    meta: dict = {"attempts": 1, "fallback": False}
    if reply is None:
        retry = messages + [
            {"role": "assistant", "content": raw},
            {"role": "user", "content": f"That reply was invalid ({error}). Reply again with only the JSON object "
                                        "in the required format, using only the listed domain and request type "
                                        "names."},
        ]
        reply, _, error2 = _parse(provider, retry)
        meta = {"attempts": 2, "fallback": reply is None, "first_error": error}
        if reply is None:
            meta.update(error=error2, standalone=message, programme="")
            return [TopicV3(text=message or "-", domain=None, request_type=None,
                            reason="LLM reply could not be parsed")], meta
    meta["standalone"] = (reply.standalone or "").strip() or message
    meta["programme"] = (reply.programme or "").strip()
    return reply.topics, meta
