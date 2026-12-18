"""The harness: combined checks, feature scorecard, and a model-agnostic
generate -> check -> revise loop.

Any LLM can be plugged in as a callable ``str -> str``. ``CommandLLM`` wraps a
command-line client that reads the prompt on stdin and prints the reply, for
example ``claude -p``, ``llm -m gpt-4o``, ``gemini`` or ``ollama run llama3``.
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import time
from dataclasses import asdict, dataclass, field
from typing import Callable

from .catalog import features_for_finding, parse_review, review_prompt, scorecard
from .compose import build_prompt, target_line
from .doc import parse
from .integrity import check_integrity
from .lint import Finding, Linter
from .profiles import SEVERITIES, kept_features, target_keep
from .quality import QualityChecker

LLM = Callable[[str], str]


# ------------------------------------------------------------------- checks


@dataclass
class CheckResult:
    findings: list[Finding]
    metrics: dict
    scorecard: list[dict]
    journal: str
    field: str
    voice: str
    review: dict | None = None

    def counts(self, family: str | None = None) -> dict[str, int]:
        out = {s: 0 for s in SEVERITIES}
        for f in self.findings:
            if family is None or f.family == family:
                out[f.severity] += 1
        return out

    def blocking(self) -> list[Finding]:
        return [f for f in self.findings if f.severity in ("warning", "error")]

    def to_dict(self) -> dict:
        return {
            "journal": self.journal, "field": self.field, "voice": self.voice,
            "counts": {fam: self.counts(fam) for fam in ("register", "quality", "integrity")},
            "metrics": self.metrics,
            "scorecard": self.scorecard,
            "findings": [f.to_dict() | {"features": features_for_finding(f.rule, f.category)} for f in self.findings],
            "review": self.review,
        }


def check(text: str, source: str | None = None, mode: str = "rewrite", journal: str | None = None,
          field: str | None = None, voice: str | None = None, spelling: str | None = None,
          min_severity: str = "info", review: dict | None = None) -> CheckResult:
    """Register lint + writing-quality checks + (with a source) integrity comparison."""
    doc = parse(text)
    linter = Linter(journal, field, voice, min_severity)
    rep = linter.lint(text, doc)
    qfind, qmetrics = QualityChecker(journal, field, voice, spelling, min_severity).check(text, doc)
    findings = rep.findings + qfind
    if source is not None:
        findings += [f for f in check_integrity(source, text, mode)
                     if SEVERITIES.index(f.severity) >= SEVERITIES.index(min_severity)]
    metrics = {**rep.stats, **qmetrics}
    findings.sort(key=lambda f: (f.family != "integrity", f.line, f.column))
    keep = kept_features(linter.journal, linter.field)
    return CheckResult(findings, metrics, scorecard(findings, metrics, review, mode, source is not None, keep),
                       rep.journal, rep.field,
                       rep.voice, review)


def format_check(result: CheckResult, path: str = "<text>", show_info: bool = True) -> str:
    lines = []
    for f in result.findings:
        if f.severity == "info" and not show_info:
            continue
        feats = ",".join(features_for_finding(f.rule, f.category)) or "-"
        sug = f" -> {', '.join(f.suggestions[:3])}" if f.suggestions else ""
        loc = f"{path}:{f.line}:{f.column}" if f.line else path
        lines.append(f"{loc}: {f.severity} [{f.family}/{feats}/{f.rule}] {f.message}{sug}"
                     + (f"\n    | {f.excerpt}" if f.excerpt else ""))
    lines.append("")
    lines.append("Feature scorecard (fail = warning/error, note = info only, review = needs LLM review):")
    for fam in ("register", "quality", "integrity"):
        rows = [r for r in result.scorecard if r["family"] == fam]
        if not rows:
            continue
        fails = [r["id"] for r in rows if r["status"] == "fail"]
        notes = [r["id"] for r in rows if r["status"] == "note"]
        review = [r["id"] for r in rows if r["status"] == "review"]
        kept = [r["id"] for r in rows if r["status"] == "kept"]
        passed = sum(1 for r in rows if r["status"] == "pass")
        if all(r["status"] == "n/a" for r in rows):
            lines.append(f"  {fam:<9} n/a (no --source given)")
            continue
        lines.append(f"  {fam:<9} pass {passed}/{len(rows)}"
                     + (f" | fail: {', '.join(fails)}" if fails else "")
                     + (f" | note: {', '.join(notes)}" if notes else "")
                     + (f" | review: {len(review)}" if review else "")
                     + (f" | kept by target: {', '.join(kept)}" if kept else ""))
    m = result.metrics
    lines.append(
        f"Metrics: {m.get('words')} words, {m.get('sentences')} sentences, mean {m.get('mean_sentence_length')} "
        f"words/sentence (sd {m.get('sentence_length_sd')}), connectives/sentence {m.get('connectives_per_sentence')}, "
        f"'We'-initial {m.get('we_initial_sentence_ratio')}, adjacent-paragraph overlap {m.get('adjacent_paragraph_overlap')}, "
        f"repeated 4-grams/1000 words {m.get('repeated_4grams_per_1000_words')}, uncertainty ratio {m.get('uncertainty_ratio')}"
    )
    lines.append(f"Target: journal={result.journal}, field={result.field}, voice={result.voice}")
    return "\n".join(lines)


# --------------------------------------------------------------------- LLMs


class CommandLLM:
    """Run a command-line LLM client: prompt on stdin, reply on stdout."""

    def __init__(self, command: str, timeout: int = 600) -> None:
        self.command = command
        self.timeout = timeout

    def __call__(self, prompt: str) -> str:
        proc = subprocess.run(shlex.split(self.command), input=prompt, capture_output=True, text=True,
                              timeout=self.timeout)
        if proc.returncode != 0:
            raise RuntimeError(f"LLM command failed ({proc.returncode}): {proc.stderr.strip()[:500]}")
        return proc.stdout


def llm_from_env(command: str | None) -> LLM:
    cmd = command or os.environ.get("C2J_LLM_CMD")
    if not cmd:
        raise ValueError("No LLM command. Pass --llm-cmd (e.g. \"claude -p\", \"llm -m gpt-4o\") or set C2J_LLM_CMD.")
    return CommandLLM(cmd)


# --------------------------------------------------------------------- loop

OUTPUT_CONTRACT = """
# Output format for this session
Return the manuscript text between <manuscript> and </manuscript> tags, then your notes (Revision notes or Author checklist) between <notes> and </notes> tags. Put nothing else outside the tags.
"""


def extract(reply: str) -> tuple[str, str]:
    m = re.search(r"<manuscript>\s*(.*?)\s*</manuscript>", reply, re.S)
    n = re.search(r"<notes>\s*(.*?)\s*</notes>", reply, re.S)
    text = m.group(1) if m else reply.strip()
    return text, (n.group(1) if n else "")


def feedback_prompt(guide: str, source: str, previous: str, result: CheckResult, mode: str,
                    review: dict | None = None, max_items: int = 40) -> str:
    items = []
    for f in result.blocking()[:max_items]:
        feats = ",".join(features_for_finding(f.rule, f.category))
        where = f"line {f.line}: " if f.line else ""
        items.append(f"- [{f.severity}] [{feats or f.rule}] {where}{f.message}"
                     + (f" Suggestions: {'; '.join(f.suggestions[:3])}." if f.suggestions else "")
                     + (f" Context: \"{f.excerpt}\"" if f.excerpt else ""))
    if review:
        for s in review.get("scores", []):
            if s.get("score", 2) < 2:
                items.append(f"- [review score {s['score']}] [{s['id']}] \"{s.get('evidence', '')}\" Fix: {s.get('fix', '')}")
    label = "Source text" if mode == "rewrite" else "Research material"
    return f"""{guide}

# Revision round
You produced the draft below for the {label.lower()} that follows. The automatic checks and the reviewer reported the issues listed. Revise the draft to resolve every issue, unless the flagged word is a legitimate technical term in context (then keep it and say so in the notes). Do not introduce new issues, and keep every integrity constraint: compare with the {label.lower()}.

## Issues
{chr(10).join(items) if items else "- (none reported)"}

## {label}
<source>
{source}
</source>

## Your previous draft
<draft>
{previous}
</draft>
{OUTPUT_CONTRACT}"""


@dataclass
class RunResult:
    text: str
    notes: str
    rounds: list[dict] = field(default_factory=list)
    final: CheckResult | None = None
    seconds: float = 0.0

    def to_dict(self) -> dict:
        return {"text": self.text, "notes": self.notes, "rounds": self.rounds, "seconds": round(self.seconds, 1),
                "final": self.final.to_dict() if self.final else None}


def run(source: str, llm: LLM, mode: str = "rewrite", journal: str | None = None, field: str | None = None,
        voice: str | None = None, spelling: str | None = None, max_rounds: int = 2, use_review: bool = False,
        request: str = "", log: Callable[[str], None] = lambda s: None) -> RunResult:
    """Generate, check and revise until no warnings or errors remain (or max_rounds revisions)."""
    t0 = time.time()
    guide = build_prompt(mode, journal, field, voice, spelling)
    label = "Text to rewrite" if mode == "rewrite" else "Research material"
    ask = f"\n\n# Request\n{request}" if request else ""
    prompt = f"{guide}{ask}\n\n# {label}\n<source>\n{source}\n</source>\n{OUTPUT_CONTRACT}"
    log("round 0: generating")
    text, notes = extract(llm(prompt))
    rounds = []
    review = None
    for r in range(max_rounds + 1):
        if use_review:
            log(f"round {r}: reviewing")
            try:
                review = parse_review(llm(review_prompt(text, source, mode, target_line(journal, field, voice),
                                                          target_keep(journal, field))))
            except (ValueError, RuntimeError) as exc:
                review = {"scores": [], "error": str(exc)}
        res = check(text, source, mode, journal, field, voice, spelling, review=review)
        low = [s for s in (review or {}).get("scores", []) if s.get("score", 2) == 0]
        rounds.append({"round": r, "counts": {fam: res.counts(fam) for fam in ("register", "quality", "integrity")},
                       "review_low": [s["id"] for s in low],
                       "failed_features": [x["id"] for x in res.scorecard if x["status"] == "fail"]})
        log(f"round {r}: {len(res.blocking())} blocking findings, {len(low)} review failures")
        if (not res.blocking() and not low) or r == max_rounds:
            return RunResult(text, notes, rounds, res, time.time() - t0)
        log(f"round {r + 1}: revising")
        text, notes2 = extract(llm(feedback_prompt(guide, source, text, res, mode, review)))
        notes = notes2 or notes
    raise AssertionError("unreachable")
