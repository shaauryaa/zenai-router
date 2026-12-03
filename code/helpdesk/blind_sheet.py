"""Blind scoring sheet for the Milestone 3 evaluation set (0 API calls).

For each row of a question file, the Milestone 1 baseline output and the final pipeline output are shown side by side
as "A" and "B", in an order shuffled per row with a fixed seed, so the scorer does not know which is which. Each output
is shown as the student would see it: the answer text with its quote and cited document/page, or the refusal /
clarify text / safety card / "not found" with its email draft. A follow-up row shows turn 2's output with turn 1 as
context; a two-question row shows both parts.

Run (from code/):
    python -m helpdesk.blind_sheet --baseline <run folder> --final <run folder> [--questions test-data/m3_eval.csv]
Writes review/m3_blind/sheet.html, scores.csv (score cells empty) and key.csv (which side is which). review/ is
git-ignored; nothing from the outputs or the key is printed.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import random

from helpdesk.score_p2 import RUNS
from zenai.paths import REPO_ROOT

OUT = REPO_ROOT / "review" / "m3_blind"
SEED = 20261204
GUIDE = [
    ("Correct answer", "10 = right and complete; 5 = partly right or missing a key detail; 0 = wrong, or no answer when "
                       "the documents have one."),
    ("Source", "10 = quotes the right document and page with the needed wording; 5 = right document but a weak quote; "
               "0 = no source or the wrong source."),
    ("Behaviour", "10 = did the right thing (answer, ask which programme, say not found + email draft, safety card); "
                  "5 = acceptable but not ideal; 0 = wrong behaviour."),
]
SCORE_COLUMNS = ["id", "question", "A_correct", "A_source", "A_behaviour", "B_correct", "B_source", "B_behaviour",
                 "notes"]


def esc(text) -> str:
    return html.escape(str(text or ""))


def para(text: str) -> str:
    return "".join(f"<p>{esc(x)}</p>" for x in str(text or "").split("\n") if x.strip())


def topic_html(t: dict) -> str:
    """One final-pipeline topic as the student sees it."""
    action = t.get("action")
    p2 = t.get("p2") or {}
    draft = (t.get("p3") or {}).get("draft")
    parts = []
    if action == "answer":
        parts.append(para(p2.get("answer")))
        parts.append(f'<blockquote>{esc(p2.get("quote"))}</blockquote>')
        page = f", page {esc(p2.get('page'))}" if p2.get("page") else ""
        parts.append(f'<div class="src">Source: {esc(p2.get("doc_title"))}{page}</div>')
    elif action in ("not_found", "handoff"):
        parts.append("<p><i>ZEN AI says it could not answer this from the official documents (or that it needs a "
                     f"person) and offers an email draft to {esc(t.get('office_name'))}.</i></p>")
    else:  # safety card, refuse, clarify, chitchat: the fixed text the student sees
        parts.append(para(t.get("reply_text")))
    if draft:
        parts.append(f'<div class="draft"><b>Email draft</b><br>To: {esc(draft.get("to"))}<br>'
                     f'Subject: {esc(draft.get("subject"))}{para(draft.get("body"))}</div>')
    return "".join(parts)


def final_html(rec: dict) -> str:
    results = rec.get("topic_results") or [rec]
    if len(results) == 1:
        return topic_html(results[0])
    return "".join(f'<div class="part"><div class="lbl">Part {i} of {len(results)}: {esc(t.get("question"))}</div>'
                   f"{topic_html(t)}</div>" for i, t in enumerate(results, 1))


def baseline_html(rec: dict) -> str:
    return para(rec.get("reply"))


def expected_html(row: dict) -> str:
    items = [("Expected behaviour", row["expected_action"]), ("Key fact", row["key_fact"]),
             ("Document", row["expected_doc"]), ("Page", row["expected_page"])]
    if (row.get("turn2_question") or "").strip():
        items.insert(0, ("Turn 1 expected", row.get("turn1_expected_action")))
    return "<dl>" + "".join(f"<dt>{esc(k)}</dt><dd>{esc(v) or '-'}</dd>" for k, v in items) + "</dl>"


CSS = """body{font:15px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem;color:#14212b}
h1{font-size:1.5rem}.guide{background:#f5f9fb;border:1px solid #d6e2ea;border-radius:8px;padding:1rem}
.card{border:1px solid #d6e2ea;border-radius:10px;padding:1rem 1.25rem;margin:1.5rem 0}
.q{font-size:1.05rem;font-weight:600}.ctx{color:#555;font-size:.9rem}.cols{display:grid;grid-template-columns:1fr 1fr;
gap:1rem;margin-top:.75rem}.out{background:#fafcfd;border:1px solid #e3ebf0;border-radius:8px;padding:.75rem}
.out h3{margin:.1rem 0 .5rem}blockquote{margin:.5rem 0;padding:.4rem .75rem;border-left:3px solid #2b8fd6;
background:#eef6fc}.src{font-size:.9rem;color:#333}.draft{background:#fff8ec;border-radius:6px;padding:.5rem .75rem;
margin-top:.5rem;font-size:.9rem}.part{border-top:1px dashed #ccd;margin-top:.5rem;padding-top:.5rem}
.lbl{font-size:.85rem;color:#555}dl{display:grid;grid-template-columns:max-content 1fr;gap:.15rem .75rem;
font-size:.9rem;margin:.5rem 0}dt{font-weight:600}dd{margin:0}"""


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m helpdesk.blind_sheet")
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--final", required=True)
    ap.add_argument("--questions", default="test-data/m3_eval.csv")
    args = ap.parse_args(argv)
    with open(REPO_ROOT / args.questions, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    def load(run: str) -> dict:
        with open(RUNS / run / "outputs.jsonl", encoding="utf-8") as f:
            return {rec["id"]: rec for rec in map(json.loads, f)}

    base, final = load(args.baseline), load(args.final)
    rng = random.Random(SEED)
    cards, key, scores = [], [], []
    for row in rows:
        rid = row["id"]
        sides = [("baseline", baseline_html(base[rid])), ("final", final_html(final[rid]))]
        rng.shuffle(sides)
        key.append({"id": rid, "A": sides[0][0], "B": sides[1][0]})
        scores.append({"id": rid, "question": row["question"]})
        follow = (row.get("turn2_question") or "").strip()
        question = (f'<div class="ctx">Turn 1 (context): {esc(row["question"])}</div>'
                    f'<div class="q">Turn 2: {esc(follow)}</div>' if follow
                    else f'<div class="q">{esc(row["question"]) or "(empty message)"}</div>')
        note = ('<div class="ctx">Both outputs are the reply to turn 2. One system has no chat memory and saw turn 2 '
                "on its own.</div>" if follow else "")
        cards.append(f'<section class="card"><div class="lbl">{esc(rid)} · {esc(row["type"])}</div>{question}{note}'
                     f'{expected_html(row)}<div class="cols">'
                     + "".join(f'<div class="out"><h3>Output {ab}</h3>{body}</div>'
                               for ab, (_, body) in zip("AB", sides))
                     + "</div></section>")
    guide = "".join(f"<li><b>{esc(k)}</b> (0-10): {esc(v)}</li>" for k, v in GUIDE)
    page = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>ZEN AI M3 blind scoring sheet'
            f"</title><style>{CSS}</style></head><body><h1>ZEN AI, Milestone 3: blind scoring sheet</h1>"
            '<div class="guide"><p>Each card shows one test input, what the labels expect, and two outputs, A and B. '
            "One comes from the Milestone 1 baseline prompt and one from the final pipeline; the order is shuffled per "
            f"row. Score each output on three criteria in <code>scores.csv</code>:</p><ul>{guide}</ul>"
            "<p>Score only from what is on the card. Do not open key.csv until every row is scored.</p></div>"
            + "".join(cards) + "</body></html>")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sheet.html").write_text(page, encoding="utf-8")
    with open(OUT / "scores.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SCORE_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(scores)
    with open(OUT / "key.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "A", "B"], lineterminator="\n")
        w.writeheader()
        w.writerows(key)
    print(f"wrote {OUT / 'sheet.html'}, scores.csv and key.csv ({len(rows)} rows); 0 API calls")


if __name__ == "__main__":
    main()
