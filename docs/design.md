# Design notes

## The problem

When asked to write a paper, general-purpose LLMs tend to produce the register of machine-learning conference papers: first-person announcements ("We propose ..."), short topic-first sentences, emphatic adverbs ("Crucially", "Remarkably"), dynamic verbs (leverage, unlock, bridge), a bulleted list of contributions at the end of the Introduction, metaphors and coined names. This is plausibly a consequence of the large share of arXiv ML papers in their training data. Researchers who submit to traditional science journals (Elsevier, RSC, ACS, Wiley, Springer Nature, Cell Press, AAAS ...) then have to rewrite the style by hand. Studies of word frequencies in the scientific literature have also documented a sharp post-2023 increase in words that LLMs over-use (for example "delve", "showcase", "underscore", "intricate", "pivotal"); see `docs/conventions.md` for references.

## What the tool changes, and what it does not

The target is the *promotional and compressed* register, not the first person. Several major publishers recommend the active voice: Nature Portfolio advises that using the active voice ("we performed the experiment ...") typically helps readers better understand concepts and results, and the ACS Style Guide recommends the active voice when it is more direct. Others differ: the Wiley Advanced portfolio asks for impersonal abstracts that avoid "we". Making every sentence passive would therefore be wrong for many targets. Voice is a per-target option (active, balanced, passive) with a default per journal profile.

The tool rewrites wording, sentence structure and paragraph organization. It never changes data, numbers, citations or the scope of claims, and it does not do journal-specific formatting (reference styles, templates). Missing information is marked with placeholders rather than invented.

## Architecture

```
src/conf2journal/data/          single source of truth (Markdown + TOML)
  core.md                       rules shared by all targets
  modes/draft.md, rewrite.md    task procedures
  lexicon.toml                  conference-register terms, alternatives, severities
  journals/*.toml               journal/publisher profiles (defaults, guidance, front matter, lint adjustments, sources)
  fields/*.toml                 field profiles
src/conf2journal/
  profiles.py                   loads the data
  compose.py                    assembles system prompts and style guides
  lint.py                       deterministic checker (stdlib only)
  cli.py                        conf2journal lint | prompt | guide | list | mcp
  mcp_server.py                 MCP server (tools, prompts, resource)
scripts/build.py                generates the artefacts below from the data
skills/conf2journal/            Claude Skill (SKILL.md + generated references + vendored linter)
dist/prompts/                   system prompts for ChatGPT, Gemini and others
dist/web/index.html             single-file prompt builder for non-programmers
```

Every distribution channel is generated from the same data, and `tests/test_build.py` fails if a generated file is out of date, so the Skill, the MCP server, the prompts and the web builder cannot drift apart. The web builder re-implements prompt assembly in JavaScript; a test checks that it produces byte-identical prompts to the Python implementation.

## Profiles

A target is the combination of a journal profile and a field profile. The journal profile supplies house conventions (voice preference, spelling, abstract and front-matter elements, section structure, policies on novelty claims); the field profile supplies disciplinary conventions (reporting of conditions and statistics, causal language, nomenclature, technical terms that must not be "corrected"). Where they conflict, the journal profile wins, and the user's explicit instructions win over both, except for the integrity constraints.

Profiles also adjust the linter: `relax` lowers the severity of a rule or category by one level, `ignore` removes it, `strict` raises it. For example the cs-ai field relaxes ML jargon and contribution lists, which are normal in CS journals; the energy field relaxes "harness" (as in harnessing solar energy); the biomedical field makes priority claims stricter.

## The linter

The linter is a set of regular expressions (from `lexicon.toml`) plus structural rules (contribution lists and bullets, roadmap paragraphs, run-in bold headings, colon reveals, rhetorical questions, fragmented sentence runs, "significant" without statistics, em-dash density, "We"-initial sentence ratio against the chosen voice). Code, math, citation commands, URLs and comments are masked before matching. It is deliberately conservative and reports severities rather than rewriting: it exists so that a model (or a person) can verify a draft or rewrite, and so that the tool can be evaluated.

## Extending

- Add a term: append a `[[term]]` to `lexicon.toml` with a test in `tests/test_lint.py` that it fires on a positive example and not on a legitimate technical use.
- Add a journal or field: add a TOML file in `data/journals` or `data/fields` (see existing files for the schema), cite official sources in `sources`, then run `python scripts/build.py` and `pytest`.
