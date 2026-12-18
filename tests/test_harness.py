from pathlib import Path

import pytest

from conf2journal.catalog import catalog, features_for_finding, parse_review, review_prompt, rules_markdown
from conf2journal.evaluate import load_case
from conf2journal.harness import check, extract, run
from conf2journal.integrity import check_integrity, citations, numbers
from conf2journal.lint import STRUCTURAL_RULES
from conf2journal.profiles import lexicon
from conf2journal.quality import QUALITY_RULES, check_quality

ROOT = Path(__file__).resolve().parents[1]


# ------------------------------------------------------------- catalogue


def test_every_feature_is_enforced():
    for f in catalog().features.values():
        assert f.checks or f.judge, f"feature {f.id} has neither checks nor a review question"


def test_every_check_reference_exists():
    known = set(STRUCTURAL_RULES) | set(QUALITY_RULES) | {t.id for t in lexicon()} | {t.category for t in lexicon()}
    for f in catalog().features.values():
        for cid in f.lint_ids:
            assert cid in known, f"{f.id}: unknown lint id {cid}"
        assert f.dimension in catalog().dimensions


def test_every_rule_maps_to_a_feature():
    unmapped = []
    for rid, (_, cat) in {**STRUCTURAL_RULES, **QUALITY_RULES}.items():
        if not features_for_finding(rid, cat):
            unmapped.append(rid)
    for t in lexicon():
        if not features_for_finding(t.id, t.category):
            unmapped.append(t.id)
    assert not unmapped, f"rules without a feature: {unmapped}"


def test_rules_markdown_covers_all_families():
    text = rules_markdown("rewrite")
    for heading in ("Register", "Writing quality", "Integrity"):
        assert heading in text
    assert "[phrasal-verbs]" in text and "[paragraph-cohesion]" in text
    assert "[preserve-numbers]" not in rules_markdown("draft")


def test_review_prompt_and_parse():
    p = review_prompt("Some text.", None, "rewrite")
    assert "certainty-calibration" in p and '"scores"' in p
    data = parse_review('noise {"scores": [{"id": "tense", "score": 1, "evidence": "x", "fix": "y"},'
                        ' {"id": "bogus", "score": 0}], "summary": "ok"} trailing')
    assert [s["id"] for s in data["scores"]] == ["tense"]


# ------------------------------------------------------------- quality


def rules(findings):
    return {f.rule for f in findings}


def test_quality_detects_repetition_and_consistency():
    text = (
        "The solid electrolyte interphase (SEI) forms on lithium. The SEI analysed here was thin.\n\n"
        "Daily coffee intake protects against type 2 diabetes in adults.\n\n"
        "We analyzed the samples again. The SEI was characterized by XPS (Figure 3) and TEM (Figure 1).\n\n"
        "In summary, daily coffee intake protects against type 2 diabetes."
    )
    found = rules(check_quality(text)[0])
    assert "near-duplicate-sentence" in found
    assert "mixed-spelling" in found
    assert "figure-order" in found


def test_quality_abbreviations():
    text = "The SEI is thin. The solid electrolyte interphase (SEI) forms later. The SEI grows.\n\nThe cathode electrolyte interphase (CEI) is not discussed."
    found = rules(check_quality(text)[0])
    assert "abbreviation-late-definition" in found
    assert "abbreviation-unused" in found


def test_quality_bare_demonstrative_and_long_sentence():
    long = "The " + " ".join(["sample"] * 50) + " was measured."
    found = rules(check_quality("This shows that the film is stable. " + long)[0])
    assert {"bare-demonstrative", "long-sentence"} <= found


def test_paragraph_disconnect():
    text = ("Lithium metal anodes offer high capacity but form dendrites during plating and stripping cycles.\n\n"
            "Graphene oxide membranes have tunable interlayer spacing and amine surface chemistry modifications.")
    assert "paragraph-disconnect" in rules(check_quality(text)[0])


# ------------------------------------------------------------- integrity


def test_integrity_numbers_and_citations():
    src = "The yield was 92% at 25 °C (n = 3) [4, 7-9]. See Figure 2."
    good = "A yield of 92% was obtained at 25 °C (n = 3) [4, 7-9], as shown in Figure 2."
    bad = "A yield of 95% was obtained at 25 °C (n = 3) [4, 7, 8, 9, 12] [CITATION NEEDED]."
    assert [f for f in check_integrity(src, good) if f.severity != "info"] == []
    r = {f.rule for f in check_integrity(src, bad)}
    assert {"number-missing", "number-added", "citation-added", "crossref-missing", "placeholder"} <= r


def test_integrity_draft_mode_allows_omission():
    src = "notes: PCE 25.4%, mean 24.6 ± 0.4%, refs [18,19]"
    out = "The champion device reached 25.4% [18]."
    assert [f for f in check_integrity(src, out, "draft") if f.severity != "info"] == []
    out2 = "The champion device reached 25.9% [18, 30]."
    assert {"number-added", "citation-added"} <= {f.rule for f in check_integrity(src, out2, "draft")}


def test_numbers_ignore_formulas_and_list_markers():
    assert numbers("1. TiO2 and Li6PS5Cl were used at 300 K.") == {"300": 1}
    assert citations(r"as shown \cite{smith2020, lee2021} and [3–5]") == {
        "cite:smith2020": 1, "cite:lee2021": 1, "ref:3": 1, "ref:4": 1, "ref:5": 1}


# ------------------------------------------------------------- harness loop


def test_check_scorecard_on_example():
    case = load_case(ROOT / "eval" / "cases" / "energy-intro.md")
    res = check(case["text"], None, "rewrite", case["journal"], case["field"])
    status = {r["id"]: r["status"] for r in res.scorecard}
    assert status["contribution-lists"] == "fail"
    assert status["preserve-numbers"] == "n/a"
    good = (ROOT / "examples" / "battery-intro.journal.md").read_text()
    res2 = check(good, case["text"], "rewrite", case["journal"], case["field"])
    assert not res2.blocking(), [f.rule for f in res2.blocking()]


def test_run_loop_revises_until_clean():
    src = "Crucially, we leverage a novel catalyst to boost the yield to 92% [3]."
    replies = iter([
        "<manuscript>Crucially, the catalyst boosts the yield to 92% [3].</manuscript><notes>n</notes>",
        "<manuscript>With this catalyst, the yield increased to 92% [3].</manuscript><notes>fixed</notes>",
    ])
    prompts = []

    def fake_llm(prompt):
        prompts.append(prompt)
        return next(replies)

    result = run(src, fake_llm, "rewrite", max_rounds=2)
    assert result.text == "With this catalyst, the yield increased to 92% [3]."
    assert len(result.rounds) == 2
    assert "emphatic-signposting" in prompts[1] and "Your previous draft" in prompts[1]
    assert not result.final.blocking()


def test_extract_without_tags():
    assert extract("plain reply") == ("plain reply", "")


@pytest.mark.parametrize("path", sorted((ROOT / "eval" / "cases").glob("*.md")), ids=lambda p: p.stem)
def test_eval_cases_have_conference_features(path):
    case = load_case(path)
    res = check(case["text"], None, case["mode"], case.get("journal"), case.get("field"))
    if case["mode"] == "rewrite":
        assert res.blocking(), f"{case['id']} should contain blocking conference features"


def test_integrity_false_positives_from_eval():
    # citations reused in draft mode, digits inside compound names, correct unit spacing
    src = "notes: Me-4PACz-F vs Me-4PACz; refs: SAM background [18,19]; 1,000 h at 65 C"
    out = "SAMs are used as hole-transport layers [18,19]. Me-4PACz-F was compared with Me-4PACz [18,19]."
    assert [f for f in check_integrity(src, out, "draft") if f.severity != "info"] == []
    from conf2journal.lint import lint_text
    assert "unit-spacing" not in {f.rule for f in lint_text("Devices were held at 65 °C for 1,000 h.").findings}
    assert "unit-spacing" in {f.rule for f in lint_text("Devices were held at 65°C.").findings}
