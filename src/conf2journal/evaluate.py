"""Evaluation runner: apply the harness to a set of cases and summarize.

A case is a Markdown file with TOML front matter between '+++' lines:

    +++
    id = "energy-intro"
    journal = "cell"
    field = "energy"
    mode = "rewrite"            # or "draft"
    request = "..."             # optional extra instructions
    must_keep = ["99.6%"]       # optional strings that must appear in the output
    +++
    (text to rewrite, or research material to draft from)
"""

from __future__ import annotations

import json
import sys
import time
import tomllib
from pathlib import Path

from .harness import check, llm_from_env, run


def parse_case(raw: str, default_id: str = "case") -> dict:
    if not raw.startswith("+++"):
        raise ValueError("case is missing +++ front matter")
    _, meta, body = raw.split("+++", 2)
    case = tomllib.loads(meta)
    case["text"] = body.strip() + "\n"
    case.setdefault("id", default_id)
    case.setdefault("mode", "rewrite")
    return case


def load_case(path: Path) -> dict:
    return parse_case(path.read_text(encoding="utf-8"), path.stem)


def summarize_counts(res) -> dict:
    return {fam: res.counts(fam) for fam in ("register", "quality", "integrity")}


def run_eval(args) -> int:
    root = Path(__file__).resolve().parents[2]
    cases_dir = Path(args.cases) if args.cases else root / "eval" / "cases"
    cases = [load_case(p) for p in sorted(cases_dir.glob("*.md"))]
    if args.only:
        cases = [c for c in cases if c["id"] in args.only]
    llm = llm_from_env(args.llm_cmd)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out_dir = Path(args.out) / stamp
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in cases:
        print(f"[eval] {case['id']} ({case['mode']}, {case.get('journal')}/{case.get('field')})", file=sys.stderr)
        before = check(case["text"], None, case["mode"], case.get("journal"), case.get("field"))
        result = run(case["text"], llm, case["mode"], case.get("journal"), case.get("field"), case.get("voice"),
                     None, args.rounds, args.review, case.get("request", ""),
                     log=lambda s: print(f"[eval]   {s}", file=sys.stderr))
        after = result.final
        missing_keep = [k for k in case.get("must_keep", []) if k not in result.text]
        row = {
            "id": case["id"], "mode": case["mode"], "journal": after.journal, "field": after.field,
            "before": summarize_counts(before), "after": summarize_counts(after),
            "rounds": result.rounds, "seconds": round(result.seconds, 1),
            "failed_features_before": [r["id"] for r in before.scorecard if r["status"] == "fail"],
            "failed_features_after": [r["id"] for r in after.scorecard if r["status"] == "fail"],
            "must_keep_missing": missing_keep,
            "metrics_before": before.metrics, "metrics_after": after.metrics,
            "review": after.review,
        }
        rows.append(row)
        (out_dir / f"{case['id']}.md").write_text(
            f"<!-- {case['id']}: journal={after.journal} field={after.field} mode={case['mode']} -->\n\n"
            f"{result.text}\n\n---\n\n{result.notes}\n", encoding="utf-8")
        (out_dir / f"{case['id']}.json").write_text(json.dumps(result.to_dict(), indent=2, ensure_ascii=False),
                                                     encoding="utf-8")
    (out_dir / "summary.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    md = summary_markdown(rows, getattr(llm, "command", "?"), args)
    (out_dir / "summary.md").write_text(md, encoding="utf-8")
    print(md)
    print(f"\nresults: {out_dir}", file=sys.stderr)
    return 0


def _fmt(c: dict) -> str:
    return f"{c['error']}/{c['warning']}/{c['info']}"


def summary_markdown(rows: list[dict], llm: str, args) -> str:
    lines = [
        "# conf2journal evaluation",
        f"LLM command: `{llm}`; max revision rounds: {args.rounds}; LLM review: {'on' if args.review else 'off'}.",
        "Counts are errors/warnings/info. 'Before' is the input text (in draft mode, the notes themselves).",
        "",
        "| Case | Target | Register before → after | Quality before → after | Integrity (after) | Rounds | Failed features after | must_keep missing |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r['journal']}/{r['field']} ({r['mode']}) | {_fmt(r['before']['register'])} → "
            f"{_fmt(r['after']['register'])} | {_fmt(r['before']['quality'])} → {_fmt(r['after']['quality'])} | "
            f"{_fmt(r['after']['integrity'])} | {len(r['rounds']) - 1} | {', '.join(r['failed_features_after']) or '-'} | "
            f"{', '.join(r['must_keep_missing']) or '-'} |"
        )
    lines.append("")
    lines.append("| Case | Metric | Before | After |")
    lines.append("| --- | --- | --- | --- |")
    for r in rows:
        for m in ("mean_sentence_length", "connectives_per_sentence", "we_initial_sentence_ratio",
                  "adjacent_paragraph_overlap", "repeated_4grams_per_1000_words"):
            lines.append(f"| {r['id']} | {m} | {r['metrics_before'].get(m)} | {r['metrics_after'].get(m)} |")
    return "\n".join(lines) + "\n"
