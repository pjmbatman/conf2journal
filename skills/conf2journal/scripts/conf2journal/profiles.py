"""Loading of the style data: core rules, mode instructions, lexicon and profiles.

All style knowledge lives in ``conf2journal/data`` as Markdown and TOML so that
it can be read and edited without touching code. This module only loads it.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from importlib import resources
from typing import Literal

Voice = Literal["active", "balanced", "passive"]
Spelling = Literal["american", "british", "either"]
Mode = Literal["draft", "rewrite"]

VOICES: tuple[str, ...] = ("active", "balanced", "passive")
SPELLINGS: tuple[str, ...] = ("american", "british", "either")
MODES: tuple[str, ...] = ("draft", "rewrite")
SEVERITIES: tuple[str, ...] = ("info", "warning", "error")


@dataclass(frozen=True)
class Term:
    id: str
    category: str
    severity: str
    patterns: tuple[str, ...]
    display: str
    alternatives: tuple[str, ...]
    note: str
    sentence_initial: bool = False
    case_sensitive: bool = False


@dataclass(frozen=True)
class Profile:
    """A journal or field profile."""

    id: str
    kind: Literal["journal", "field"]
    name: str
    summary: str
    guidance: str
    covers: tuple[str, ...] = ()
    aliases: tuple[str, ...] = ()
    voice: str | None = None
    spelling: str | None = None
    front_matter: tuple[dict, ...] = ()
    relax: tuple[str, ...] = ()
    ignore: tuple[str, ...] = ()
    strict: tuple[str, ...] = ()
    keep: tuple[dict, ...] = ()  # catalogue features this target keeps, overriding the general rule
    sources: tuple[str, ...] = ()
    extra: dict = field(default_factory=dict)


def target_keep(journal: str | None = None, field: str | None = None) -> set[str]:
    """Kept features for a journal/field pair given by name."""
    return kept_features(get_profile("journal", journal), get_profile("field", field))


def kept_features(*profiles: Profile) -> set[str]:
    """Feature ids that the given profiles keep (the general rule does not apply)."""
    return {k["feature"] for p in profiles if p is not None for k in p.keep}


def _data():
    return resources.files("conf2journal") / "data"


def read_text(*parts: str) -> str:
    node = _data()
    for part in parts:
        node = node / part
    return node.read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def core_rules() -> str:
    return read_text("core.md")


@lru_cache(maxsize=None)
def mode_instructions(mode: str) -> str:
    if mode not in MODES:
        raise ValueError(f"Unknown mode {mode!r}; choose one of {', '.join(MODES)}")
    return read_text("modes", f"{mode}.md")


@lru_cache(maxsize=1)
def lexicon() -> tuple[Term, ...]:
    raw = tomllib.loads(read_text("lexicon.toml"))
    terms = []
    for t in raw["term"]:
        terms.append(
            Term(
                id=t["id"],
                category=t["category"],
                severity=t.get("severity", "warning"),
                patterns=tuple(t["patterns"]),
                display=t.get("display", t["id"]),
                alternatives=tuple(t.get("alternatives", ())),
                note=t.get("note", ""),
                sentence_initial=bool(t.get("sentence_initial", False)),
                case_sensitive=bool(t.get("case_sensitive", False)),
            )
        )
    return tuple(terms)


def _load_profile(kind: str, filename: str) -> Profile:
    raw = tomllib.loads(read_text(f"{kind}s", filename))
    lint = raw.get("lint", {})
    defaults = raw.get("defaults", {})
    known = {
        "id", "name", "summary", "guidance", "covers", "aliases", "defaults",
        "front_matter", "lint", "sources", "keep",
    }
    return Profile(
        id=raw["id"],
        kind=kind,  # type: ignore[arg-type]
        name=raw["name"],
        summary=raw.get("summary", "").strip(),
        guidance=raw.get("guidance", "").strip(),
        covers=tuple(raw.get("covers", ())),
        aliases=tuple(raw.get("aliases", ())),
        voice=defaults.get("voice"),
        spelling=defaults.get("spelling"),
        front_matter=tuple(raw.get("front_matter", ())),
        relax=tuple(lint.get("relax", ())),
        ignore=tuple(lint.get("ignore", ())),
        strict=tuple(lint.get("strict", ())),
        keep=tuple(raw.get("keep", ())),
        sources=tuple(raw.get("sources", ())),
        extra={k: v for k, v in raw.items() if k not in known},
    )


@lru_cache(maxsize=None)
def profiles(kind: str) -> dict[str, Profile]:
    """Return all profiles of a kind ("journal" or "field"), keyed by id."""
    if kind not in ("journal", "field"):
        raise ValueError("kind must be 'journal' or 'field'")
    out: dict[str, Profile] = {}
    for entry in sorted((_data() / f"{kind}s").iterdir(), key=lambda p: p.name):
        if entry.name.endswith(".toml"):
            prof = _load_profile(kind, entry.name)
            out[prof.id] = prof
    return out


def _normalize(name: str) -> str:
    return name.strip().lower().replace("_", "-").replace(" ", "-")


def get_profile(kind: str, name: str | None) -> Profile:
    """Find a profile by id, alias or name; ``None`` gives the generic profile."""
    table = profiles(kind)
    key = _normalize(name or "generic")
    if key in table:
        return table[key]
    for prof in table.values():
        if key in (_normalize(a) for a in prof.aliases) or key == _normalize(prof.name):
            return prof
    choices = ", ".join(sorted(table))
    raise KeyError(f"Unknown {kind} {name!r}. Available: {choices}")


def resolve_settings(
    journal: Profile, field_: Profile, voice: str | None, spelling: str | None
) -> tuple[str, str]:
    """Voice and spelling: explicit choice > journal default > field default > fallback."""
    v = voice or journal.voice or field_.voice or "balanced"
    s = spelling or journal.spelling or field_.spelling or "either"
    if v not in VOICES:
        raise ValueError(f"voice must be one of {', '.join(VOICES)}")
    if s not in SPELLINGS:
        raise ValueError(f"spelling must be one of {', '.join(SPELLINGS)}")
    return v, s
