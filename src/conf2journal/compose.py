"""Assembly of model-agnostic system prompts from the style data."""

from __future__ import annotations

from collections import defaultdict

from .catalog import rules_markdown
from .profiles import Profile, get_profile, lexicon, mode_instructions, core_rules, resolve_settings

CATEGORY_TITLES = {
    "intensifier": "Intensifiers and emphatic openers",
    "promotional-verb": "Promotional verbs",
    "promotional-adjective": "Promotional adjectives",
    "priority-claim": "Priority and certainty claims",
    "metaphor": "Metaphors, idioms and coined names",
    "ml-jargon": "ML-community jargon",
    "llm-boilerplate": "Vocabulary over-represented in LLM output",
    "informal": "Informal language",
    "stance": "Stance toward prior work and outlook",
    "reader-address": "Addressing the reader",
    "rhetorical-template": "Rhetorical phrase templates",
    "phrasal-verb": "Phrasal verbs",
    "symbols": "Symbols and typography in prose",
    "slide-formatting": "Slide-like formatting",
    "over-correction": "Over-correction (stilted prose)",
    "wordiness": "Wordiness",
    "self-reference": "The work presented as a product",
    "cross-reference": "Cross-references",
    "expository": "Lecture-style openers",
}

VOICE_TEXT = {
    "active": (
        "Active voice. Use first-person 'we' for the authors' actions and decisions; keep phenomena, "
        "materials and results as the subject of observations. Use the passive only where the agent "
        "is irrelevant."
    ),
    "balanced": (
        "Balanced. Use the passive for routine experimental procedures (Methods) and the active voice, "
        "including 'we', for reasoning, interpretation and the statement of aims."
    ),
    "passive": (
        "Impersonal. Minimize first-person forms; use passive or impersonal constructions with the "
        "phenomenon or result as the subject. Do not hide causation: if an agent matters, name it."
    ),
}

SPELLING_TEXT = {
    "american": "American English spelling (analyze, color, behavior, sulfur).",
    "british": "British English spelling (analyse, colour, behaviour), unless the journal specifies -ize forms.",
    "either": "American or British spelling, used consistently; keep the spelling of the input text.",
}


def _role(mode: str) -> str:
    action = (
        "rewrite scientific text into the register of a traditional peer-reviewed journal"
        if mode == "rewrite"
        else "draft scientific manuscripts in the register of a traditional peer-reviewed journal"
    )
    return (
        f"You are an experienced scientific editor. Your task is to {action}. "
        "You change wording, sentence structure and paragraph organization; you never change the science. "
        "Many language models default to the register of machine-learning conference papers "
        "(first-person announcements, short punchy sentences, emphatic adverbs, dynamic verbs such as "
        "leverage or unlock, bulleted contribution lists, metaphors and coined names). "
        "That register is not appropriate for the target journal, and the rules below describe what to "
        "write instead. The aim is not to make the text passive: it is to remove promotion and to make "
        "evidence, mechanism and qualification carry the argument."
    )


def _profile_block(p: Profile, heading: str) -> str:
    parts = [f"## {heading}: {p.name}"]
    if p.covers:
        parts.append("Applies to: " + ", ".join(p.covers) + ".")
    if p.summary:
        parts.append(p.summary)
    if p.guidance:
        parts.append(p.guidance)
    if p.keep:
        lines = ["Conventions of this target that override the general rules above (keep them):"]
        for k in p.keep:
            lines.append(f"- [{k['feature']}] {k['note']}")
        parts.append("\n".join(lines))
    if p.front_matter:
        fm = ["Front-matter elements (write them only when requested; these are the only places where "
              "bullet points are appropriate):"]
        for item in p.front_matter:
            line = f"- {item['name']}"
            if item.get("limit"):
                line += f" ({item['limit']})"
            if item.get("notes"):
                line += f": {item['notes']}"
            fm.append(line)
        parts.append("\n".join(fm))
    return "\n\n".join(parts)


def lexicon_block(field: Profile | None = None, journal: Profile | None = None) -> str:
    relaxed = set()
    ignored = set()
    for p in (field, journal):
        if p:
            relaxed |= set(p.relax)
            ignored |= set(p.ignore)
    groups: dict[str, list[str]] = defaultdict(list)
    for t in lexicon():
        if t.id in ignored or t.category in ignored:
            continue
        alts = "; ".join(a for a in t.alternatives[:4])
        flag = " (tolerated in this field when used in its technical sense)" if (
            t.id in relaxed or t.category in relaxed
        ) else ""
        groups[t.category].append(f"- {t.display} -> {alts}{flag}")
    out = [
        "## Lexicon: conference-register wording and alternatives",
        "Treat these as signals, not as a find-and-replace list: choose the alternative that fits the "
        "sentence, and often the best revision deletes the word and lets the data carry the point. "
        "Keep a listed word when it is a technical term in context.",
    ]
    for cat, title in CATEGORY_TITLES.items():
        if groups.get(cat):
            out.append(f"### {title}\n" + "\n".join(groups[cat]))
    return "\n\n".join(out)


def build_prompt(
    mode: str = "rewrite",
    journal: str | None = None,
    field: str | None = None,
    voice: str | None = None,
    spelling: str | None = None,
    include_lexicon: bool = True,
) -> str:
    """Return a complete system prompt for the given target."""
    jp = get_profile("journal", journal)
    fp = get_profile("field", field)
    v, s = resolve_settings(jp, fp, voice, spelling)
    target = "\n".join(
        [
            "# Target",
            f"- Journal: {jp.name}",
            f"- Field: {fp.name}",
            f"- Voice: {VOICE_TEXT[v]}",
            f"- Spelling: {SPELLING_TEXT[s]}",
            "- Where the journal profile and the field profile differ, follow the journal profile; "
            "where the user's instructions differ from both, follow the user, except for the integrity "
            "constraints, which always apply.",
        ]
    )
    blocks = [
        _role(mode),
        target,
        mode_instructions(mode).strip(),
        core_rules().strip(),
        rules_markdown(mode),
        "# Target-specific conventions",
        _profile_block(jp, "Journal"),
        _profile_block(fp, "Field"),
    ]
    if include_lexicon:
        blocks.append(lexicon_block(fp, jp))
    return "\n\n".join(b for b in blocks if b) + "\n"


def style_guide(journal: str | None = None, field: str | None = None, voice: str | None = None,
                spelling: str | None = None) -> str:
    """Mode-independent guide: target, core rules, profiles and lexicon."""
    jp = get_profile("journal", journal)
    fp = get_profile("field", field)
    v, s = resolve_settings(jp, fp, voice, spelling)
    return "\n\n".join(
        [
            f"# conf2journal style guide\n\n- Journal: {jp.name}\n- Field: {fp.name}\n- Voice: {VOICE_TEXT[v]}\n"
            f"- Spelling: {SPELLING_TEXT[s]}",
            core_rules().strip(),
            rules_markdown("rewrite"),
            "# Target-specific conventions",
            _profile_block(jp, "Journal"),
            _profile_block(fp, "Field"),
            lexicon_block(fp, jp),
        ]
    ) + "\n"


def target_line(journal: str | None = None, field: str | None = None, voice: str | None = None) -> str:
    jp = get_profile("journal", journal)
    fp = get_profile("field", field)
    v, _ = resolve_settings(jp, fp, voice, None)
    return f"Target journal: {jp.name}. Field: {fp.name}. Voice: {v}."
