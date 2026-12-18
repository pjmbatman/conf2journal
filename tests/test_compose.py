import pytest

from conf2journal.compose import build_prompt, style_guide
from conf2journal.profiles import get_profile, lexicon, profiles, resolve_settings


def test_all_profiles_load_and_have_content():
    for kind in ("journal", "field"):
        table = profiles(kind)
        assert "generic" in table
        for p in table.values():
            assert p.name and p.guidance, p.id


def test_aliases_resolve():
    assert get_profile("field", "batteries").id == "energy"
    assert get_profile("field", "ML").id == "cs-ai"
    assert get_profile("journal", None).id == "generic"
    with pytest.raises(KeyError):
        get_profile("journal", "no-such-journal")


def test_alias_uniqueness():
    for kind in ("journal", "field"):
        seen = {}
        for p in profiles(kind).values():
            for key in (p.id, *p.aliases):
                assert key not in seen or seen[key] == p.id, f"{kind} alias {key} used by {seen.get(key)} and {p.id}"
                seen[key] = p.id


def test_profile_lint_ids_exist():
    from conf2journal.lint import STRUCTURAL_RULES

    known = {t.id for t in lexicon()} | {t.category for t in lexicon()} | set(STRUCTURAL_RULES)
    known |= {c for _, c in STRUCTURAL_RULES.values()}
    for kind in ("journal", "field"):
        for p in profiles(kind).values():
            for rid in (*p.relax, *p.ignore, *p.strict):
                assert rid in known, f"{kind}/{p.id}: unknown lint id {rid}"


@pytest.mark.parametrize("mode", ["draft", "rewrite"])
def test_prompt_contains_all_parts(mode):
    text = build_prompt(mode, "generic", "energy")
    assert "Integrity constraints" in text
    assert "Field: Energy" in text
    assert "leverage" in text
    assert ("Task: rewrite" in text) == (mode == "rewrite")
    assert ("Task: draft" in text) == (mode == "draft")


def test_voice_resolution_order():
    j = get_profile("journal", "generic")
    f = get_profile("field", "physics")
    assert resolve_settings(j, f, None, None)[0] == "balanced"  # journal default wins over field
    assert resolve_settings(j, f, "passive", None)[0] == "passive"  # explicit choice wins


def test_style_guide_without_task():
    text = style_guide("generic", "chemistry")
    assert "Task:" not in text
    assert "IUPAC" in text


def test_no_lexicon_option():
    assert "## Lexicon" not in build_prompt("rewrite", include_lexicon=False)
