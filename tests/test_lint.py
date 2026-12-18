from pathlib import Path

import pytest

from conf2journal.lint import lint_text, split_sentences

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def rules(report):
    return {f.rule for f in report.findings}


def test_conference_example_is_flagged():
    text = (EXAMPLES / "battery-intro.conference.md").read_text()
    report = lint_text(text, field="energy")
    found = rules(report)
    for expected in [
        "emphatic-opener", "leverage", "unlock", "novel", "boost", "unprecedented", "pave-the-way",
        "contribution-list", "contribution-bullets", "ablation", "roadmap", "first-time",
        "significant-without-statistics", "contraction",
    ]:
        assert expected in found, expected
    assert report.counts()["error"] >= 3


def test_journal_example_is_clean():
    text = (EXAMPLES / "battery-intro.journal.md").read_text()
    report = lint_text(text, field="energy")
    assert report.findings == [], [f.rule for f in report.findings]


@pytest.mark.parametrize(
    "sentence",
    [
        "The difference was significant (P < 0.01, two-sided t-test).",
        "Expression was significantly higher in treated mice (n = 6, P = 0.003).",
    ],
)
def test_significant_with_statistics_is_allowed(sentence):
    assert "significant-without-statistics" not in rules(lint_text(sentence))


def test_significant_without_statistics_is_flagged():
    assert "significant-without-statistics" in rules(lint_text("The catalyst significantly improves the yield."))


def test_technical_terms_are_not_flagged():
    text = (
        "The heart beats regularly. Laser ablation was used to deposit the films. "
        "Genetic ablation of the gene reduced growth. The superconducting transition occurred at 9 K."
    )
    found = rules(lint_text(text, field="life-sciences"))
    assert "ablation" not in found
    assert "outperform" not in found
    assert "informal-quantity" not in found


def test_field_relaxation_for_cs_ai():
    text = "Our contributions are as follows: we report an ablation study of each component."
    generic = lint_text(text)
    cs = lint_text(text, field="cs-ai")
    sev = {f.rule: f.severity for f in generic.findings}
    sev_cs = {f.rule: f.severity for f in cs.findings}
    assert sev["contribution-list"] == "error"
    assert "contribution-list" not in sev_cs  # cs-ai keeps contribution lists
    assert sev["ablation"] == "warning"
    assert sev_cs.get("ablation") in ("info", None)


def test_harness_relaxed_in_energy():
    text = "Photovoltaic devices harness solar energy."
    assert any(f.rule == "harness" and f.severity == "warning" for f in lint_text(text).findings)
    assert not any(f.rule == "harness" and f.severity != "info" for f in lint_text(text, field="energy").findings)


def test_latex_citations_and_math_are_masked():
    text = r"\section{Intro} The yield increased \cite{novel2020,leverage} as shown in $x_{novel}$. % novel comment"
    found = rules(lint_text(text))
    assert "novel" not in found
    assert "leverage" not in found


def test_percent_in_markdown_does_not_hide_text():
    text = "The efficiency reached 99.6% and this unprecedented value was obtained."
    assert "unprecedented" in rules(lint_text(text))


def test_bullets_allowed_in_highlights():
    text = "## Highlights\n\n- A LiF-rich interphase forms in situ\n- Coulombic efficiency reached 99.6%\n"
    found = rules(lint_text(text))
    assert "main-text-bullets" not in found


def test_run_in_heading():
    text = "Some text.\n\n**Key insight.** The interphase controls deposition.\n"
    assert "run-in-heading" in rules(lint_text(text))


def test_em_dash_detection():
    assert "em-dash" in rules(lint_text("The result \u2014 a large one \u2014 was reproducible."))
    assert "em-dash" not in rules(lint_text("Temperatures of 20--30 K were used."))


def test_voice_density():
    text = " ".join(["We measured the sample."] * 6)
    passive = lint_text(text, voice="passive")
    active = lint_text(text, voice="active")
    assert any(f.rule == "we-subject-density" and f.severity == "warning" for f in passive.findings)
    assert any(f.rule == "we-subject-density" and f.severity == "info" for f in active.findings)


def test_sentence_splitting_handles_abbreviations():
    s = split_sentences("As shown in Fig. 2, the yield rose (e.g. to 90%). Smith et al. reported this. Next.")
    assert len(s) == 3


def test_min_severity_filter():
    text = "Notably, the yield increased. We leverage the catalyst."
    report = lint_text(text, min_severity="warning")
    assert all(f.severity in ("warning", "error") for f in report.findings)
