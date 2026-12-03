"""Router-only check (Milestone 3, router P1 v3.2): run a P1 v3 router version on every row of the seen and practice
sets and compare each topic's domain / request_type / report with the replies P1 v3.1 gave in its saved C1b runs.
No search, no P2, no P3: one router call per turn (cached calls are free).

Run (from code/):  python -m helpdesk.router_check [--router v3.2] [--max-calls N]

For a follow-up row, turn 1 runs with no history and turn 2 with the SAME history the v3.1 run passed to turn 2 (its
saved out["history"]), so both versions read the same input. An empty question makes no router call and is skipped.
Saves test-data/runs/m3_c2_router_check_<timestamp>/ (outputs.jsonl, run_meta.json, table.md). The required checks
(docs/iteration_log.md, C2) are printed and saved: F25, F26 report=true; Q23 not_campus; every policy question
report=false.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime

from helpdesk import pipeline, router_v3, safety
from helpdesk.score_p2 import RUNS, git_info
from zenai.paths import REPO_ROOT, TEST_DATA
from zenai.providers import ProviderError

SETS = (("questions.csv", "m3_c1b_seen_20261203-182225"),
        ("fresh2_questions.csv", "m3_c1b_fresh2_20261203-182821"),
        ("m3_practice.csv", "m3_c1b_practice_20261203-182838"))
SAFETY_ROWS = ("F25", "F26")
PRIVACY_ROWS = ("Q23",)


def saved_replies(run: str) -> dict:
    """{(row id, turn): (router topics, history passed)} from a saved final_test run."""
    out = {}
    with open(RUNS / run / "outputs.jsonl", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("turn1"):
                out[(rec["id"], 1)] = (((rec["turn1"].get("router") or {}).get("topics") or []), [])
                out[(rec["id"], 2)] = (((rec.get("router") or {}).get("topics") or []), rec.get("history") or [])
            else:
                out[(rec["id"], 1)] = (((rec.get("router") or {}).get("topics") or []), rec.get("history") or [])
    return out


def labels(topics: list[dict]) -> str:
    return " + ".join(f"{t.get('domain')}/{t.get('request_type')}" + ("/report" if t.get("report") else "")
                      for t in topics) or "-"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m helpdesk.router_check")
    ap.add_argument("--router", default="v3.2", choices=[v for v in pipeline.V3_ROUTERS])
    ap.add_argument("--max-calls", type=int, default=80)
    args = ap.parse_args(argv)
    provider = pipeline.default_provider()
    if hasattr(provider, "use_profile"):
        provider.use_profile("eval")
    provider.allow_fallback = False
    started = datetime.now()
    records = []
    for name, run in SETS:
        old = saved_replies(run)
        with open(TEST_DATA / name, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            turns = [(1, row["question"])]
            if (row.get("turn2_question") or "").strip():
                turns.append((2, row["turn2_question"]))
            for turn, message in turns:
                if not message.strip():
                    continue
                before, history = old.get((row["id"], turn), ([], []))
                if provider.stats()["calls_made"] + 2 > args.max_calls:
                    sys.exit(f"stopped before {row['id']}: call budget {args.max_calls}. Nothing saved.")
                try:
                    topics, meta = router_v3.classify(message, provider, history, version=args.router)
                except ProviderError as e:
                    sys.exit(f"stopped at {row['id']}: {type(e).__name__}: {e}\nNothing saved.")
                after = [t.model_dump() for t in topics]
                key = lambda ts: [(t.get("domain"), t.get("request_type")) for t in ts]  # noqa: E731
                rec = {"set": name, "id": row["id"], "turn": turn, "message": message, "history": history,
                       "expected_action": row["expected_action"], "v3_1": before, "new": after, "meta": meta,
                       "changed": key(before) != key(after),
                       "safety_trigger": [safety.trigger(t, t.get("text") or message) for t in after]}
                records.append(rec)
                print(f"{row['id']} t{turn}: {labels(before):<40} -> {labels(after):<48}"
                      f"{' CHANGED' if rec['changed'] else ''}")

    def first_report(rid):
        r = next((r for r in records if r["id"] == rid and r["turn"] == 1), None)
        return bool(r and any(t.get("report") for t in r["new"]))

    def is_not_campus(rid):
        r = next((r for r in records if r["id"] == rid and r["turn"] == 1), None)
        return bool(r and r["new"] and r["new"][0].get("request_type") == "not_campus")

    policy_reports = [f"{r['id']} t{r['turn']}" for r in records
                      if r["id"] not in SAFETY_ROWS and any(t.get("report") for t in r["new"])]
    checks = {"F25_report": first_report("F25"), "F26_report": first_report("F26"),
              "Q23_not_campus": is_not_campus("Q23"),
              "other_rows_with_report_true": policy_reports,
              "rows_changed": [f"{r['id']} t{r['turn']}" for r in records if r["changed"]]}
    stats = provider.stats()
    run_id = f"m3_c2_router_check_{started.strftime('%Y%m%d-%H%M%S')}"
    folder = RUNS / run_id
    folder.mkdir(parents=True)
    with open(folder / "outputs.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    meta = {"run_id": run_id, "title": f"Router-only check: P1 {args.router} vs P1 v3.1's saved C1b replies",
            "started": started.isoformat(timespec="seconds"), "finished": datetime.now().isoformat(timespec="seconds"),
            "runner": "code/helpdesk/router_check.py", "router": args.router,
            "router_prompt_file": router_v3.PROMPT_FILES[args.router].relative_to(REPO_ROOT).as_posix(),
            "router_prompt_sha256": router_v3.file_sha256(args.router),
            "router_template_words": router_v3.word_count(args.router),
            "compared_with": [run for _, run in SETS], "settings": provider.metadata(), "checks": checks,
            "git": git_info(), "api_calls": stats["calls_made"], "cache_hits": stats["cache_hits"]}
    (folder / "run_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [f"# {meta['title']} ({run_id})", "",
             f"Commit {meta['git']['commit'][:10]}{' (uncommitted changes)' if meta['git']['dirty'] else ''}; "
             f"API calls {stats['calls_made']}, cache hits {stats['cache_hits']}.", "",
             "| Set | Id | Turn | Expected action | v3.1 domain/request_type | "
             f"{args.router} domain/request_type/report | Changed | Safety path |", "|---|---|---|---|---|---|---|---|"]
    for r in records:
        lines.append(f"| {r['set']} | {r['id']} | {r['turn']} | {r['expected_action']} | {labels(r['v3_1'])} | "
                     f"{labels(r['new'])} | {'yes' if r['changed'] else ''} | "
                     f"{'; '.join(x for x in r['safety_trigger'] if x)} |")
    lines += ["", "## Checks", ""] + [f"- {k}: {v}" for k, v in checks.items()]
    (folder / "table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nsaved {folder}\n" + "\n".join(f"{k}: {v}" for k, v in checks.items())
          + f"\nAPI calls {stats['calls_made']}, cache hits {stats['cache_hits']}")


if __name__ == "__main__":
    main()
