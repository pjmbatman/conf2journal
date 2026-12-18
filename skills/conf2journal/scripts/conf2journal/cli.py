"""Command-line interface.

  conf2journal check   FILE [--source SRC]   register + quality (+ integrity) checks with a feature scorecard
  conf2journal lint    FILE                  register checks only
  conf2journal run     FILE --llm-cmd CMD    generate -> check -> revise loop with any CLI LLM
  conf2journal prompt                        system prompt for any LLM
  conf2journal review-prompt FILE            rubric prompt for an LLM reviewer
  conf2journal guide | list | features | eval | mcp
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .compose import build_prompt, style_guide
from .profiles import MODES, SEVERITIES, SPELLINGS, VOICES, profiles


def _target_args(p: argparse.ArgumentParser, with_spelling: bool = True) -> None:
    p.add_argument("-j", "--journal", default=None, help="journal profile id or alias (see 'conf2journal list')")
    p.add_argument("-f", "--field", default=None, help="field profile id or alias")
    p.add_argument("--voice", choices=VOICES, default=None, help="override the profile's default voice")
    if with_spelling:
        p.add_argument("--spelling", choices=SPELLINGS, default=None, help="override the profile's spelling")


def _read(path: str) -> str:
    return sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="conf2journal",
        description="Make LLM-written manuscripts read like traditional journal articles, not ML conference papers.",
    )
    parser.add_argument("--version", action="version", version=f"conf2journal {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="register + writing-quality (+ integrity) checks with a feature scorecard")
    p_check.add_argument("file", help="text to check (Markdown, LaTeX or plain; '-' for stdin)")
    p_check.add_argument("--source", help="source text (rewrite) or research material (draft) for integrity checks")
    p_check.add_argument("-m", "--mode", choices=MODES, default="rewrite")
    _target_args(p_check)
    p_check.add_argument("--min-severity", choices=SEVERITIES, default="info")
    p_check.add_argument("--fail-on", choices=(*SEVERITIES, "never"), default="error")
    p_check.add_argument("--format", choices=("text", "json"), default="text")

    p_lint = sub.add_parser("lint", help="register checks only (conference-style wording and structure)")
    p_lint.add_argument("files", nargs="*", help="files to check (default: stdin)")
    _target_args(p_lint, with_spelling=False)
    p_lint.add_argument("--min-severity", choices=SEVERITIES, default="info")
    p_lint.add_argument("--fail-on", choices=(*SEVERITIES, "never"), default="error")
    p_lint.add_argument("--format", choices=("text", "json"), default="text")

    p_run = sub.add_parser("run", help="draft or rewrite with an LLM, then check and revise automatically")
    p_run.add_argument("file", help="text to rewrite, or research material to draft from ('-' for stdin)")
    p_run.add_argument("-m", "--mode", choices=MODES, default="rewrite")
    _target_args(p_run)
    p_run.add_argument("--llm-cmd", help="LLM command reading the prompt on stdin (e.g. \"claude -p\"); default $C2J_LLM_CMD")
    p_run.add_argument("--rounds", type=int, default=2, help="maximum revision rounds after the first draft")
    p_run.add_argument("--review", action="store_true", help="also score rubric features with the LLM each round")
    p_run.add_argument("--request", default="", help="extra instructions, e.g. which sections to draft")
    p_run.add_argument("-o", "--output", help="write the final text here")
    p_run.add_argument("--report", help="write the JSON run report here")

    p_prompt = sub.add_parser("prompt", help="print a system prompt for any LLM")
    p_prompt.add_argument("-m", "--mode", choices=MODES, default="rewrite")
    _target_args(p_prompt)
    p_prompt.add_argument("--no-lexicon", action="store_true", help="omit the lexicon (shorter prompt)")
    p_prompt.add_argument("-o", "--output", help="write to a file instead of stdout")

    p_rev = sub.add_parser("review-prompt", help="print the rubric prompt for an LLM reviewer")
    p_rev.add_argument("file")
    p_rev.add_argument("--source")
    p_rev.add_argument("-m", "--mode", choices=MODES, default="rewrite")
    _target_args(p_rev, with_spelling=False)

    p_guide = sub.add_parser("guide", help="print the style guide for a target (no task instructions)")
    _target_args(p_guide)

    sub.add_parser("list", help="list journal and field profiles")
    sub.add_parser("features", help="print the feature catalogue (Markdown)")

    p_eval = sub.add_parser("eval", help="run the evaluation cases with an LLM and summarize the results")
    p_eval.add_argument("--cases", default=None, help="directory of cases (default: eval/cases in the repository)")
    p_eval.add_argument("--llm-cmd")
    p_eval.add_argument("--rounds", type=int, default=2)
    p_eval.add_argument("--review", action="store_true")
    p_eval.add_argument("--only", nargs="*", help="case ids to run")
    p_eval.add_argument("--out", default="eval/results", help="directory for results")

    sub.add_parser("mcp", help="run the MCP server on stdio")

    args = parser.parse_args(argv)
    try:
        return _dispatch(args)
    except (KeyError, ValueError, FileNotFoundError, RuntimeError) as exc:
        print(f"conf2journal: {exc.args[0] if exc.args else exc}", file=sys.stderr)
        return 2


def _dispatch(args) -> int:
    if args.cmd == "check":
        from .harness import check, format_check

        text = _read(args.file)
        source = _read(args.source) if args.source else None
        res = check(text, source, args.mode, args.journal, args.field, args.voice, args.spelling, args.min_severity)
        if args.format == "json":
            json.dump(res.to_dict(), sys.stdout, indent=2, ensure_ascii=False)
            print()
        else:
            print(format_check(res, "<stdin>" if args.file == "-" else args.file))
        worst = max((SEVERITIES.index(f.severity) for f in res.findings), default=-1)
        return 1 if args.fail_on != "never" and worst >= SEVERITIES.index(args.fail_on) else 0

    if args.cmd == "lint":
        from .lint import format_report, lint_text

        worst, results = -1, []
        for path in args.files or ["-"]:
            report = lint_text(_read(path), args.journal, args.field, args.voice, args.min_severity)
            worst = max([worst] + [SEVERITIES.index(f.severity) for f in report.findings])
            if args.format == "json":
                results.append({"path": path, **report.to_dict()})
            else:
                print(format_report(report, "<stdin>" if path == "-" else path))
        if args.format == "json":
            json.dump(results if len(results) > 1 else results[0], sys.stdout, indent=2, ensure_ascii=False)
            print()
        return 1 if args.fail_on != "never" and worst >= SEVERITIES.index(args.fail_on) else 0

    if args.cmd == "run":
        from .harness import format_check, llm_from_env, run

        text = _read(args.file)
        if text.startswith("+++"):  # an evaluation case: use its target unless overridden
            from .evaluate import parse_case

            case = parse_case(text)
            text = case["text"]
            args.journal = args.journal or case.get("journal")
            args.field = args.field or case.get("field")
            args.request = args.request or case.get("request", "")
            if case.get("mode") and args.mode == "rewrite":
                args.mode = case["mode"]
        result = run(text, llm_from_env(args.llm_cmd), args.mode, args.journal, args.field, args.voice,
                     args.spelling, args.rounds, args.review, args.request,
                     log=lambda s: print(f"[conf2journal] {s}", file=sys.stderr))
        if args.output:
            Path(args.output).write_text(result.text + "\n", encoding="utf-8")
        else:
            print(result.text)
            if result.notes:
                print("\n---\n" + result.notes)
        if args.report:
            Path(args.report).write_text(json.dumps(result.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        print("\n" + format_check(result.final, "output", show_info=False), file=sys.stderr)
        return 0

    if args.cmd == "prompt":
        text = build_prompt(args.mode, args.journal, args.field, args.voice, args.spelling,
                            include_lexicon=not args.no_lexicon)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
        return 0

    if args.cmd == "review-prompt":
        from .catalog import review_prompt
        from .compose import target_line
        from .profiles import target_keep

        sys.stdout.write(review_prompt(_read(args.file), _read(args.source) if args.source else None, args.mode,
                                       target_line(args.journal, args.field, args.voice),
                                       target_keep(args.journal, args.field)) + "\n")
        return 0

    if args.cmd == "guide":
        sys.stdout.write(style_guide(args.journal, args.field, args.voice, args.spelling))
        return 0

    if args.cmd == "features":
        from .catalog import features_markdown

        sys.stdout.write(features_markdown())
        return 0

    if args.cmd == "list":
        for kind in ("journal", "field"):
            print(f"{kind.capitalize()} profiles:")
            for pid, prof in profiles(kind).items():
                extra = f" (aliases: {', '.join(prof.aliases)})" if prof.aliases else ""
                defaults = ", ".join(x for x in (prof.voice and f"voice={prof.voice}",
                                                 prof.spelling and f"spelling={prof.spelling}") if x)
                print(f"  {pid:<14} {prof.name}{' [' + defaults + ']' if defaults else ''}{extra}")
            print()
        return 0

    if args.cmd == "eval":
        from .evaluate import run_eval

        return run_eval(args)

    if args.cmd == "mcp":
        from .mcp_server import run as run_mcp

        run_mcp()
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
