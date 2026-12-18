"""Rules derived from the corpus study, and false positives found by running the
checker on human-written journal articles (research/corpus_study/linter_validation.md)."""
import pytest

from conf2journal.doc import parse
from conf2journal.harness import check
from conf2journal.lint import lint_text


def rules(text, **kw):
    return {f.rule for f in check(text, **kw).findings}


# ----------------------------------------------------------------- new rules

@pytest.mark.parametrize("text, rule", [
    ("Our method outperforms the baselines.", "our-method"),
    ("The proposed framework is evaluated on three datasets.", "our-method"),
    ("In this paper, the effect of pressure is examined.", "this-paper"),
    ("We propose a graph network for property prediction.", "propose-artefact"),
    ("Proofs are given in Appendix C.", "appendix-ref"),
    ("As discussed in Section 4, the error decreases.", "section-number-ref"),
    ("Let x denote the input concentration.", "imperative-opener"),
    ("Specifically, the films were annealed twice.", "specifically-opener"),
    ("This work builds on prior work on solid electrolytes.", "build-upon"),
])
def test_corpus_markers_are_flagged(text, rule):
    assert rule in rules(text)


@pytest.mark.parametrize("text", [
    "We propose that the interphase forms by reduction of the anion.",
    "Details are given in SI Appendix, Fig. S3.",
    "Consistent with this model, the rate increased.",
])
def test_journal_usages_are_not_flagged(text):
    found = rules(text)
    assert not found & {"propose-artefact", "appendix-ref", "imperative-opener"}, found


def test_present_tense_narration_in_results():
    text = ("# Title\n\n## Results\n\nWe train the model for 100 epochs. We then evaluate it on the test set, "
            "and we observe a lower error. We compare it with the baseline.\n")
    assert "present-tense-narration" in rules(text)
    past = text.replace("We train", "We trained").replace("evaluate", "evaluated").replace(
        "we observe", "we observed").replace("We compare", "We compared")
    assert "present-tense-narration" not in rules(past)
    # Interpretation in the Discussion is in the present tense.
    disc = text.replace("## Results", "## Discussion")
    assert "present-tense-narration" not in rules(disc)


def test_heading_title_case():
    text = "# Title\n\n## Performance Of The Proposed Catalyst\n\nThe catalyst was stable.\n"
    assert "heading-title-case" in rules(text)
    assert "heading-title-case" not in rules(text.replace("Performance Of The Proposed Catalyst",
                                                          "Performance of the catalyst in LiPF6 electrolyte"))
    # IEEE uses Title Case for headings.
    assert "heading-title-case" not in rules(text, journal="ieee")


def test_contrast_templates_capped_not_banned():
    one = "The gain is not from the coating but from the interphase, as shown by the control cells."
    assert "contrast-template-density" not in rules(one)
    many = ("The gain is not from size, but from data. It is not just faster; it is better. "
            "The method is not only fast but also accurate.")
    assert "contrast-template-density" in rules(many)


def test_title_heading_does_not_hide_sections():
    doc = parse("# A study of X\n\n## Introduction\n\nText here.\n\n## Methods\n\nMore text.\n")
    tops = [b.top_section for b in doc.blocks if b.kind == "paragraph"]
    assert tops == ["Introduction", "Methods"]


# ------------------------------------------- false positives from journal articles

@pytest.mark.parametrize("text, rule", [
    ("VO2 is known to have overoxidized surface layers.", "numeral-start"),
    ("At 30 min, the morphology changed.", "numeral-start"),
    ("The PDOS in Fig. 4h shows the Co d orbitals.", "unit-spacing"),
    ("The potential was 0.2 V vs SCE.", "ampersand"),
    ("Membranes were blocked with 5% (w/v) milk.", "ampersand"),
    ("The electrode contained 10 wt% super P.", "informal-quantity"),
    ("The complex turned out to be inactive.", "pv-end-up"),
    ("Cells were washed 3× with PBS at 100× magnification.", "times-x"),
    ("Domain patterns are clearly visible in the amplitude map.", "clearly"),
    ("Surprisingly, the knockout mice survived.", "emphatic-opener"),
])
def test_journal_false_positives_fixed(text, rule):
    assert rule not in rules(text)


def test_formula_parentheses_are_not_definitions():
    text = ("Palladium acetate (Pd(OAc)2) was used. The Pd(OAc)2 system was active, "
            "and Pd(OAc)2 was recovered.")
    found = rules(text)
    assert "abbreviation-redefined" not in found


def test_methods_sections_exempt_from_repetition_rules():
    text = ("# T\n\n## Methods\n\n### Synthesis of 9a\n\nYellow powder; mp 228 °C; yield 81% after recrystallization "
            "from ethanol.\n\n### Synthesis of 9b\n\nYellow powder; mp 245 °C; yield 78% after recrystallization "
            "from ethanol.\n")
    assert "near-duplicate-sentence" not in rules(text)


def test_significant_is_strict_in_biomedical_only():
    s = "The treatment significantly reduced tumour size."
    gen = [f.severity for f in lint_text(s).findings if f.rule == "significant-without-statistics"]
    bio = [f.severity for f in lint_text(s, field="biomedical").findings if f.rule == "significant-without-statistics"]
    assert gen == ["info"] and bio == ["warning"]


def test_combined_placeholders_are_masked():
    text = "Prior work in Asian populations is limited [CITATION NEEDED; AUTHOR: verify the claim]."
    assert "undefined-abbreviation" not in rules(text)


IEEE_INTRO = """# Title

## Introduction

Vision transformers require large training sets [1]. Distillation reduces this requirement [2].

The main contributions of this paper are as follows:

- We propose a token-level distillation loss for vision transformers.
- A training schedule that halves the number of epochs.
- We show an accuracy of 82.9% on ImageNet with 300 epochs.
"""


def test_ieee_keeps_contribution_lists():
    from conf2journal.catalog import review_prompt
    from conf2journal.compose import build_prompt
    from conf2journal.profiles import target_keep

    generic = check(IEEE_INTRO)
    assert {"contribution-list", "contribution-bullets"} <= {f.rule for f in generic.findings}
    # every item of the list counts as a contribution bullet, not as a generic main-text bullet
    assert "main-text-bullets" not in {f.rule for f in generic.findings}

    ieee = check(IEEE_INTRO, journal="ieee", field="cs-ai")
    found = {f.rule for f in ieee.findings}
    assert not found & {"contribution-list", "contribution-bullets", "main-text-bullets"}, found
    status = {r["id"]: r["status"] for r in ieee.scorecard}
    assert status["contribution-lists"] == "kept"

    assert "contribution-lists" in target_keep("ieee")
    rubric = review_prompt(IEEE_INTRO, keep=target_keep("ieee"))
    assert "- contribution-lists:" not in rubric
    assert "- contribution-lists:" in review_prompt(IEEE_INTRO)
    prompt = build_prompt("rewrite", journal="ieee", field="cs-ai")
    assert "[contribution-lists] Keep the authors' contribution list" in prompt
    # hype inside the kept list is still flagged
    assert "novel" in {f.rule for f in check(IEEE_INTRO.replace("a token-level", "a novel token-level"),
                                                journal="ieee").findings}


@pytest.mark.parametrize("journal, field", [("acm", None), (None, "cs-ai"), ("elsevier", "cs-ai")])
def test_acm_and_cs_ai_keep_contribution_lists(journal, field):
    res = check(IEEE_INTRO, journal=journal, field=field)
    assert not {f.rule for f in res.findings} & {"contribution-list", "contribution-bullets", "main-text-bullets"}
    assert {r["id"]: r["status"] for r in res.scorecard}["contribution-lists"] == "kept"


def test_science_journals_still_merge_contribution_lists():
    for journal, field in [("nature", "energy"), ("acs", "chemistry"), ("elsevier", None)]:
        rules_found = {f.rule for f in check(IEEE_INTRO, journal=journal, field=field).findings}
        assert "contribution-list" in rules_found, (journal, field)


# --- false positives found on a real energy manuscript (RSC/EES) ------------------

def test_elevated_temperature_is_not_llm_vocabulary():
    text = ("# Results\n\nTests at elevated temperature alone leave a wide range. The cells were aged at "
            "elevated temperatures and elevated pressure. Heating elevates the temperature of the stack.\n")
    assert not [f for f in lint_text(text).findings if f.rule == "llm-verbs"]


def test_elevate_as_promotional_verb_is_still_flagged():
    text = "# Introduction\n\nThis framework elevates our understanding and has elevated the field.\n"
    assert len([f for f in lint_text(text).findings if f.rule == "llm-verbs"]) == 2


def test_proper_noun_and_back_matter_do_not_count_as_mixed_spelling():
    text = ("# Results\n\nThe saving for a complete test programme was not evaluated. The Graduate Program "
            "of the institute provided the cells.\n\n# Acknowledgements\n\nThis work was supported by the "
            "Innovation Technology Development Program of the Foundation.\n")
    res = check(text)
    assert not [f for f in res.findings if f.rule == "mixed-spelling"]


def test_mixed_spelling_still_detected_in_ordinary_words():
    text = "# Results\n\nThe test programme ran for a year. A second program of tests followed.\n"
    assert [f for f in check(text).findings if f.rule == "mixed-spelling"]


def test_abstract_restated_in_body_is_not_near_duplicate():
    sent = "Inferring lifetime from early cycles is an inverse problem in which some degradation properties are unidentifiable."
    text = f"# Title\n\n## Abstract\n\n{sent} Here the intervals are calibrated.\n\n## Introduction\n\n{sent} The cells differ.\n"
    assert not [f for f in check(text).findings if f.rule == "near-duplicate-sentence"]
    body_twice = f"# Title\n\n## Introduction\n\n{sent} The cells differ.\n\n## Discussion\n\n{sent}\n"
    assert [f for f in check(body_twice).findings if f.rule == "near-duplicate-sentence"]


def test_parallel_sentences_with_different_values_are_not_near_duplicates():
    text = ("# Results\n\nIn the current change, two bracketing reference cells lower the lifetime range from "
            "18.7-fold to 3.3-fold. The cells were cycled.\n\nIn the temperature change, two bracketing reference "
            "cells lower the lifetime range from 11.4-fold to 6.9-fold. The cells aged.\n")
    assert not [f for f in check(text).findings if f.rule == "near-duplicate-sentence"]
    same = text.replace("11.4-fold to 6.9-fold", "18.7-fold to 3.3-fold").replace("temperature", "current")
    assert [f for f in check(same).findings if f.rule == "near-duplicate-sentence"]
