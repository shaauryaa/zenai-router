"""The Milestone 1 baseline system, as proposed in Milestone 1: ONE prompt (prompts/v0/P_baseline_m1.md), no router,
no quote check, no handoff draft, no conversation memory.

For each message: plain BM25 over the whole knowledge base on the raw message (kb_search.search(message, k=5)),
the sections in the pipeline's format (pipeline.format_sections), one chat_text call, and the plain-text reply saved
as it is. A follow-up row sends its turn 2 on its own (the baseline has no memory); a two-question row sends the whole
message. Nothing is scored here: the outputs are scored by hand (blind) from the saved run.

Run (from code/):
    python -m helpdesk.baseline_m1 --questions test-data/m3_eval.csv --name m3_before_baseline --no-fallback
Saves test-data/runs/<name>_<timestamp>/ (outputs.jsonl, run_meta.json). --no-fallback: a provider error stops the
run (nothing saved) instead of answering with the fallback model. --max-calls N stops (nothing saved) before a row
that could take the run past N API calls. --quiet prints only the run folder, API calls and cache hits.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime

from helpdesk import kb_search, pipeline
from helpdesk.score_p2 import RUNS, git_info
from zenai.paths import PROMPTS, REPO_ROOT
from zenai.providers import ProviderError

PROMPT_FILE = PROMPTS / "v0" / "P_baseline_m1.md"


def load_template() -> str:
    text = PROMPT_FILE.read_text(encoding="utf-8")
    if pipeline.TEMPLATE_MARKER not in text:
        raise ValueError(f"{PROMPT_FILE} has no {pipeline.TEMPLATE_MARKER} line")
    return text.split(pipeline.TEMPLATE_MARKER, 1)[1].lstrip("\n")


def file_sha256() -> str:
    return hashlib.sha256(PROMPT_FILE.read_bytes()).hexdigest()


def message_for(row: dict) -> tuple[str, str]:
    """(the message the baseline gets, which part of the row it is)."""
    turn2 = (row.get("turn2_question") or "").strip()
    if turn2:
        return turn2, "turn 2 on its own (no memory)"
    return row["question"], "whole message"


def baseline_answer(message: str, provider) -> dict:
    """One message through the baseline: BM25 top 5 over the whole KB, the M1 prompt, the plain-text reply."""
    out = {"message": message, "retrieval": [], "prompt_sha256": None, "reply": None, "llm_calls": 0,
           "model_used": None}
    hits = kb_search.search(message, k=5)
    out["retrieval"] = [{"id": h.chunk.id, "file": h.chunk.file, "title": h.chunk.title, "office": h.chunk.office,
                         "page": h.chunk.page, "score": h.score} for h in hits]
    prompt = pipeline.fill(load_template(), message, pipeline.format_sections(hits))
    out["prompt_sha256"] = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    used = getattr(provider, "models_used", None)
    start = len(used) if used is not None else 0
    out["reply"] = provider.chat_text([{"role": "user", "content": prompt}])
    out["llm_calls"] = 1
    out["model_used"] = "+".join(dict.fromkeys(used[start:])) if used is not None else None
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m helpdesk.baseline_m1")
    ap.add_argument("--questions", required=True, help="question file, path from the repo root")
    ap.add_argument("--name", default="baseline_m1", help="run folder name prefix")
    ap.add_argument("--label", default="", help="status of the questions, e.g. 'M3 evaluation set, unseen'")
    ap.add_argument("--max-calls", type=int, help="stop (nothing saved) before a row that could exceed N API calls")
    ap.add_argument("--no-fallback", action="store_true",
                    help="kept for old command lines: runs always use the eval retry profile (no fallback model)")
    ap.add_argument("--quiet", action="store_true", help="print only the run folder, API calls and cache hits")
    args = ap.parse_args(argv)
    say = (lambda *a, **k: None) if args.quiet else print
    questions = (REPO_ROOT / args.questions).resolve()
    with open(questions, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    provider = pipeline.default_provider()
    if hasattr(provider, "use_profile"):
        provider.use_profile("eval")  # long retries, never the fallback model: a provider error stops the run
    provider.allow_fallback = False
    started = datetime.now()
    records = []
    for row in rows:
        if args.max_calls is not None and provider.stats()["calls_made"] + 1 > args.max_calls:
            sys.exit(f"stopped before {row['id']}: the budget of {args.max_calls} API calls could be exceeded. "
                     "Nothing saved.")
        message, sent = message_for(row)
        try:
            out = baseline_answer(message, provider)
        except ProviderError as e:
            sys.exit(f"stopped at {row['id']}: {type(e).__name__}: {e}\nNothing saved; no error recorded as an answer.")
        records.append({"id": row["id"], "question": row["question"], "turn2_question": row.get("turn2_question", ""),
                        "sent": sent, "expected_action": row["expected_action"], "key_fact": row["key_fact"], **out})
        say(f"{row['id']}: {out['reply'][:100]!r}  (calls so far {provider.stats()['calls_made']})")

    stats = provider.stats()
    run_id = f"{args.name}_{started.strftime('%Y%m%d-%H%M%S')}"
    template = load_template()
    v1 = pipeline.load_template("v1")
    meta = {"run_id": run_id,
            "title": "Milestone 1 baseline: one prompt, BM25 top 5 over the whole KB on the raw message, plain text; "
                     "no router, no quote check, no handoff, no memory",
            "started": started.isoformat(timespec="seconds"), "finished": datetime.now().isoformat(timespec="seconds"),
            "runner": "code/helpdesk/baseline_m1.py", "questions": (questions.relative_to(REPO_ROOT) if questions.is_relative_to(REPO_ROOT)
                                                  else questions).as_posix(),
            "question_status": args.label, "n_questions": len(records), "settings": provider.metadata(),
            "prompt_file": PROMPT_FILE.relative_to(REPO_ROOT).as_posix(), "prompt_sha256": file_sha256(),
            "template_sha256": hashlib.sha256(template.encode("utf-8")).hexdigest(),
            "template_identical_to_p2_v1": template == v1,
            "search": "helpdesk.kb_search.search(message, k=5): BM25 over every kb folder",
            "followup_rows": "turn 2 sent on its own (no memory)", "two_question_rows": "whole message sent",
            "no_fallback": not getattr(provider, "allow_fallback", False),
            "retry_profile": getattr(provider, "profile", None),
            "models_used": sorted({m for r in records for m in (r["model_used"] or "").split("+") if m}),
            "git": git_info(), "api_calls": stats["calls_made"], "cache_hits": stats["cache_hits"]}
    folder = RUNS / run_id
    folder.mkdir(parents=True)
    with open(folder / "outputs.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    (folder / "run_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"saved {folder}\nAPI calls {stats['calls_made']}, cache hits {stats['cache_hits']}")


if __name__ == "__main__":
    main()
