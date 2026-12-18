"""MCP server exposing the conf2journal style guide, prompts and linter.

The server does not call a language model. It gives the connected model (Claude,
or any MCP-capable client) the target-specific style guide and a deterministic
check of its own output, so that the model drafts or rewrites in journal
register and can verify the result.

Run with ``conf2journal mcp`` or ``python -m conf2journal.mcp_server``.
Works with the MCP Python SDK 1.x (FastMCP) and 2.x (MCPServer).
"""

from __future__ import annotations

from .compose import build_prompt, style_guide
from .lint import lint_text
from .profiles import core_rules, profiles

try:  # MCP Python SDK >= 2
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # MCP Python SDK 1.x
    from mcp.server.fastmcp import FastMCP as _Server  # type: ignore[no-redef]

INSTRUCTIONS = (
    "conf2journal helps you write or rewrite scientific manuscripts in the register of traditional "
    "journals (Elsevier, Nature, Science, Cell Press, ACS, RSC, Wiley, IEEE, ACM ...) instead of the "
    "register of ML conference papers. Before drafting or rewriting manuscript text, call get_style_guide "
    "with the target journal and field (call list_targets if unsure of the ids). After writing, call "
    "lint_manuscript on your output and revise any error or warning that is not a legitimate technical use. "
    "Never change data, numbers, citations or the scope of claims; use placeholders such as "
    "[CITATION NEEDED] for missing information."
)

server = _Server(name="conf2journal", instructions=INSTRUCTIONS)


@server.tool()
def list_targets() -> dict:
    """List the available journal and field profiles with their default voice and spelling."""
    out = {}
    for kind in ("journal", "field"):
        out[kind + "s"] = [
            {
                "id": p.id,
                "name": p.name,
                "aliases": list(p.aliases),
                "default_voice": p.voice,
                "default_spelling": p.spelling,
                "summary": p.summary,
            }
            for p in profiles(kind).values()
        ]
    out["voices"] = ["active", "balanced", "passive"]
    out["modes"] = ["draft", "rewrite"]
    return out


@server.tool()
def get_style_guide(
    journal: str = "generic",
    field: str = "generic",
    mode: str = "rewrite",
    voice: str | None = None,
    spelling: str | None = None,
) -> str:
    """Return the full instructions for drafting ("draft") or rewriting ("rewrite") text for a target journal
    and field: task procedure, core journal-register rules, journal and field conventions, and the lexicon of
    conference-register wording with alternatives. voice: active | balanced | passive (default: the journal's
    preference). spelling: american | british | either."""
    return build_prompt(mode, journal, field, voice, spelling)


@server.tool()
def lint_manuscript(
    text: str,
    journal: str = "generic",
    field: str = "generic",
    voice: str | None = None,
    min_severity: str = "info",
) -> dict:
    """Check text for conference-register features (promotional vocabulary, emphatic openers, contribution
    lists, run-in bold headings, 'significant' without statistics, em-dash density, fragmented sentences ...).
    Returns findings with line, severity, message and suggested alternatives, plus summary statistics.
    Severities are adjusted to the journal and field profile."""
    return lint_text(text, journal, field, voice, min_severity).to_dict()


@server.resource("conf2journal://core-rules", name="core-rules", mime_type="text/markdown")
def core_rules_resource() -> str:
    """The journal-register rules shared by all targets."""
    return core_rules()


@server.prompt()
def rewrite_to_journal(text: str, journal: str = "generic", field: str = "generic", voice: str = "") -> str:
    """Rewrite conference-style text into the register of the target journal and field."""
    guide = build_prompt("rewrite", journal, field, voice or None)
    return f"{guide}\n\n# Text to rewrite\n\n{text}\n"


@server.prompt()
def draft_manuscript(material: str, sections: str = "Introduction", journal: str = "generic",
                     field: str = "generic", voice: str = "") -> str:
    """Draft manuscript sections in journal register from notes, results and references."""
    guide = build_prompt("draft", journal, field, voice or None)
    return f"{guide}\n\n# Sections to write\n\n{sections}\n\n# Research material\n\n{material}\n"


def run() -> None:
    server.run()


if __name__ == "__main__":
    run()
