"""Command-line interface: ``conf2journal {lint,prompt,guide,list,mcp}``."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .compose import build_prompt, style_guide
from .lint import format_report, lint_text
from .profiles import MODES, SEVERITIES, SPELLINGS, VOICES, profiles


def _target_args(p: argparse.ArgumentParser, with_spelling: bool = True) -> None:
    p.add_argument("-j", "--journal", default=None, help="journal profile id or alias (see 'conf2journal list')")
    p.add_argument("-f", "--field", default=None, help="field profile id or alias")
    p.add_argument("--voice", choices=VOICES, default=None, help="override the profile's default voice")
    if with_spelling:
        p.add_argument("--spelling", choices=SPELLINGS, default=None, help="override the profile's spelling")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="conf2journal",
        description="Make LLM-written manuscripts read like traditional journal articles, not ML conference papers.",
    )
    parser.add_argument("--version", action="version", version=f"conf2journal {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_lint = sub.add_parser("lint", help="report conference-register wording and structure in text files")
    p_lint.add_argument("files", nargs="*", help="files to check (default: stdin)")
    _target_args(p_lint, with_spelling=False)
    p_lint.add_argument("--min-severity", choices=SEVERITIES, default="info")
    p_lint.add_argument("--fail-on", choices=(*SEVERITIES, "never"), default="error",
                        help="exit with status 1 if a finding of this severity or higher exists")
    p_lint.add_argument("--format", choices=("text", "json"), default="text")

    p_prompt = sub.add_parser("prompt", help="print a system prompt for any LLM")
    p_prompt.add_argument("-m", "--mode", choices=MODES, default="rewrite")
    _target_args(p_prompt)
    p_prompt.add_argument("--no-lexicon", action="store_true", help="omit the lexicon (shorter prompt)")
    p_prompt.add_argument("-o", "--output", help="write to a file instead of stdout")

    p_guide = sub.add_parser("guide", help="print the style guide for a target (no task instructions)")
    _target_args(p_guide)

    sub.add_parser("list", help="list journal and field profiles")
    sub.add_parser("mcp", help="run the MCP server on stdio")

    args = parser.parse_args(argv)

    try:
        if args.cmd == "lint":
            return _cmd_lint(args)
        if args.cmd == "prompt":
            text = build_prompt(args.mode, args.journal, args.field, args.voice, args.spelling,
                                include_lexicon=not args.no_lexicon)
            if args.output:
                with open(args.output, "w", encoding="utf-8") as fh:
                    fh.write(text)
            else:
                sys.stdout.write(text)
            return 0
        if args.cmd == "guide":
            sys.stdout.write(style_guide(args.journal, args.field, args.voice, args.spelling))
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
        if args.cmd == "mcp":
            from .mcp_server import run

            run()
            return 0
    except (KeyError, ValueError) as exc:
        print(f"conf2journal: {exc.args[0] if exc.args else exc}", file=sys.stderr)
        return 2
    return 0


def _cmd_lint(args) -> int:
    sources = args.files or ["-"]
    worst = -1
    results = []
    for path in sources:
        text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        report = lint_text(text, args.journal, args.field, args.voice, args.min_severity)
        for f in report.findings:
            worst = max(worst, SEVERITIES.index(f.severity))
        if args.format == "json":
            results.append({"path": path, **report.to_dict()})
        else:
            print(format_report(report, "<stdin>" if path == "-" else path))
    if args.format == "json":
        json.dump(results if len(results) > 1 else results[0], sys.stdout, indent=2, ensure_ascii=False)
        print()
    if args.fail_on != "never" and worst >= SEVERITIES.index(args.fail_on):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
