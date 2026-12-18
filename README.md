<div align="center">

# conf2journal

**Make LLMs write manuscripts in the register of science journals, not ML conference papers.**

[![tests](https://github.com/pjmbatman/conf2journal/actions/workflows/test.yml/badge.svg)](https://github.com/pjmbatman/conf2journal/actions/workflows/test.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)](pyproject.toml)
[![MCP server](https://img.shields.io/badge/MCP-server-6E56CF)](#any-mcp-client)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill%20%26%20plugin-D97757)](#claude-code-plugin)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[Quick start](#quick-start) · [How it works](#how-it-works) · [What changes](#what-changes) · [Evidence](#evidence) · [Targets](#targets) · [한국어 README](README.ko.md)

</div>

---

Ask Claude, ChatGPT or Gemini to write a paper and you usually get **NeurIPS prose**: *"We propose …"*, punchy fragments, *Crucially,* and *Remarkably,*, *leverage*, *unlock* and *bridge the gap*, a bulleted list of contributions, catchy method names. Elsevier, RSC, ACS, Wiley, Nature, Science and Cell Press journals expect something else, so researchers end up rewriting the style by hand.

**conf2journal** is a harness that makes any LLM **draft** in journal register or **rewrite** into it, then **checks** the result and sends it back for revision until it is clean. Data, numbers and citations are never changed.

| ❌ Conference register | ✅ Journal register |
| --- | --- |
| Lithium-metal anodes promise a dramatic leap in energy density. But there's a catch: dendrites. Dendrites short the cell. Cells fail. | Lithium-metal anodes are regarded as a route to substantially higher energy density than graphite-based anodes, because lithium metal has a high theoretical specific capacity and a low electrochemical potential [CITATION NEEDED]. Their practical use, however, is limited by the growth of lithium dendrites, which can penetrate the separator and cause internal short circuits [CITATION NEEDED]. |
| Remarkably, FluoroShield boosts Coulombic efficiency to 99.6% and enables 800 cycles at 3 mA cm−2, an unprecedented result that paves the way for next-generation batteries. | With this additive, the Coulombic efficiency reached 99.6%, and cells were cycled for 800 cycles at 3 mA cm−2 [AUTHOR: specify areal capacity, electrolyte volume, temperature and capacity retention]. |
| Our contributions are as follows: • We propose FluoroShield, the first additive that … | Here, we report an electrolyte additive, FluoroShield, that undergoes in situ fluorination to form a LiF-rich interphase … |

<sub>Full example in <a href="examples/"><code>examples/</code></a>. The checker reports 4 errors, 15 warnings and 13 notes on the left-hand text and none on the right.</sub>

## At a glance

| 📚 Feature catalogue | 🔎 Deterministic checks | 🎯 Targets | 📊 Evidence |
| :---: | :---: | :---: | :---: |
| **62 features**<br>in 14 dimensions | **145 rules**<br>94 lexicon entries (305 patterns)<br>+ 51 structural, quality and integrity rules | **11 journal profiles**<br>× **10 field profiles** | **137 human-written papers**<br>63 conference papers vs 74 journal articles |

Three families of features:

- **Register**: what separates conference from journal style.
- **Writing quality**: basic craft in any register, such as cohesion between paragraphs and sections, repetition, consistency and clarity.
- **Integrity**: numbers, citations and cross-references stay unchanged, and nothing is invented.

The full catalogue is in [`docs/features.md`](docs/features.md). Each feature has the conference habit, the journal convention, a rule, examples, variation by journal and field, measured corpus rates, and how it is checked.

## How it works

```mermaid
flowchart LR
    S["📝 Source text<br/>or notes"] --> P["Prompt built from the catalogue<br/>+ journal & field profile"]
    P --> L["🤖 Any LLM<br/>drafts or rewrites"]
    L --> C{"🔎 Check<br/>register · quality · integrity<br/>+ optional LLM rubric"}
    C -- "findings" --> F["Feedback prompt"] --> L
    C -- "clean" --> O["✅ Journal-register text<br/>+ revision notes or author checklist"]
```

1. **Prompt.** The rules, journal conventions and field conventions are compiled into one system prompt for the chosen task (`draft` or `rewrite`).
2. **Generate.** Any LLM writes the text, whether Claude, GPT, Gemini or a local model.
3. **Check.**
   - Deterministic rules flag conference wording, slide-like structure, weak cohesion and repetition.
   - A source-versus-output comparison catches any changed number, citation or cross-reference.
   - An LLM rubric scores the features that need judgement, such as the introduction funnel and claim calibration.
   - Every finding is mapped to a feature, so the result is a per-feature scorecard.
4. **Revise.** The findings go back to the model until the text is clean, for at most N rounds.

## What changes

A sample of the 62 features. Each row is a rule the model receives and, where possible, a check that verifies it.

| Dimension | Conference habit | Journal convention |
| --- | --- | --- |
| **Stance** | *novel*, *remarkable*, *simple yet powerful*, *for the first time* | Merit shown by measured values and comparison with cited work |
| **Self-reference** | *In this paper, we propose a novel framework. Our method …* | *In this study, a graph-based classifier was developed …* |
| **Tense** | *We train the model and we observe …* | *The films were annealed at 400 °C, and the capacity decreased to …* |
| **Sentences** | *Dendrites form. Cells short. Cells fail.* | One sentence with an explicit causal link (*because*, *which leads to*) |
| **Phrase templates** | *not X, but Y* · *It's not just X — it's Y* · *The key idea is …* | The claim stated directly; templates allowed but not repeated |
| **Phrasal verbs** | *find out*, *come up with*, *look into*, *build on* | *determine*, *develop*, *investigate*, *extend* (*carry out* is fine) |
| **Lecture openers** | *Let x denote …* · *Specifically, …* · *Note that …* | *where x is …*, or the detail stated directly |
| **Section structure** | Related Work · Preliminaries · Method · Experiments · Ablations | Introduction · Results · Discussion · Methods (per journal) |
| **Headings** | *Why Does It Work?* · *Putting It All Together* | *Origin of the improved cycling stability* (sentence case) |
| **Cross-references** | *see Appendix C*, *as discussed in Section 4* | *Supplementary Fig. S3*, *see Methods* |
| **Symbols** | *2x faster*, *w.r.t.*, arrows in prose | *twofold*, *with respect to*; `~`, `±`, `%` and en-dash ranges are fine |
| **Evidence** | *significantly improves* (no test), *beats SOTA* | *increased from 62% to 91% (n = 6, P = 0.003)* |
| **Cohesion** *(quality)* | Paragraphs that do not connect; repeated phrases | Topic continuity between paragraphs and sections, no near-duplicate sentences |
| **Integrity** | — | Numbers, citations and cross-references unchanged; gaps marked `[CITATION NEEDED]` or `[AUTHOR: …]` |

> [!NOTE]
> **It does not force the passive voice.** Nature Portfolio advises the active voice, and the ACS Style Guide recommends it when it is more direct. The Wiley Advanced journals want impersonal abstracts. Voice is an option (`active` · `balanced` · `passive`) with a default for each journal. The goal is to remove conference **hype and compression**, not to make the prose stiff.

> [!IMPORTANT]
> **It never changes the science.** Data, units, statistics, citations and the scope of claims stay as they are. Missing information becomes a placeholder and is never invented. Claims may be weakened to match the evidence but are never strengthened. Reference styles and templates are out of scope.

## Evidence

The rules began with style guides and with the habits LLMs show when they write papers. They were then **measured against human-written text**:

- **Conference corpus:** 63 NeurIPS, ICML and ICLR main-track papers from 2023–2025 (265k words).
- **Journal corpus:** 74 open-access articles from 2019–2022 in 17 chemistry, materials, energy, life-science, biomedical and CS journals (367k words).

The method and all tables are in [`research/corpus_study/`](research/corpus_study/).

| Measured difference | Conference | Journal |
| --- | ---: | ---: |
| Past tense among verbs after *we* | 6% | **63%** |
| *was / were* per 10k words | 6.9 | **157** |
| *our method / approach / framework* per 10k words | **18.0** | 0.95 |
| *Appendix* vs *Supplementary* per 10k words | **15.7** vs 0.9 | 0.06 vs **18.2** |
| Papers with bold run-in paragraph labels | **71%** | 3% |
| Papers with a Related Work section | **73%** | 0% |
| Title Case headings | **69%** | 17% |
| Mean sentence / paragraph length (words) | 21 / 93 | **26 / 144** |

**What the corpus corrected:**

- **Symbols:** journals use *more* `~`, `×`, `%`, `±` and en-dash ranges than conference papers, so these are allowed.
- ***Not X but Y*, *not only … but also*:** equally rare in both human corpora. One use is fine; only repetition, an LLM habit, is flagged.
- **No difference, so left alone:** em dashes, sentence-initial *This/These*, *However* and *may*.
- ***We*:** appears in 95% of journal articles, so it is capped at about one sentence in seven, not removed.

**Validation of the checker.** Every rule was also run on the same 137 papers ([`linter_validation.md`](research/corpus_study/linter_validation.md)).

- The median conference paper gets **236** register findings per 10k words; the median journal article gets **70**. The two distributions do not overlap (AUC 1.00).
- False positives found on real journal prose were fixed and covered by regression tests. Examples: *VO2 is*, *Fig. 4h*, *0.2 V vs SCE*, *5% (w/v)*, *super P*.

### Evaluation

Nine cases across fields, run with `claude -p`, up to two revision rounds and the LLM review on ([`eval/`](eval/)). Counts are errors / warnings / notes.

| Case | Target | Register findings before → after | Integrity errors |
| --- | --- | :---: | :---: |
| energy-intro | Cell (Joule) · energy | 6 / 13 / 13 → **0 / 0 / 0** | 0 |
| environmental-intro | Elsevier · environmental | 4 / 9 / 9 → **0 / 0 / 0** | 0 |
| chemistry-abstract | ACS · chemistry | 1 / 11 / 3 → **0 / 0 / 0** | 0 |
| clinical-discussion | generic · biomedical | 1 / 5 / 0 → **0 / 0 / 0** | 0 |
| lifesci-results | Cell · life sciences | 0 / 7 / 12 → **0 / 0 / 0** | 0 |
| physics-intro | Nature · physics | 0 / 6 / 5 → **0 / 0 / 0** | 0 |
| materials-results | Wiley · materials | 0 / 8 / 5 → **0 / 0 / 1** | 0 |
| cs-ai-intro | IEEE · cs-ai | 0 / 5 / 7 → **0 / 0 / 3** | 0 |
| energy-draft | Nature · energy (draft from notes) | — → **0 / 0 / 0** | 0 |

In every case, the strings that had to be kept (values, terms) were kept. Mean sentence length and connectives per sentence went up, and repeated phrasing went down.

## Targets

A target is a **journal profile** plus a **field profile**. Aliases work, for example `joule` → `cell`, `jacs` → `acs` and `batteries` → `energy`. Run `conf2journal list` to see them all.

| Journal profile | Voice | Conventions encoded |
| --- | :---: | --- |
| `nature` (Nature, Nat. Commun., Nat. Energy …) | active | Accessible to non-specialists, *Here we show* summary paragraph, OED spelling, no effusive wording |
| `science` (Science, Sci. Adv.) | balanced | 100–125-word abstract, no claims of priority or future work |
| `cell` (Cell, Joule, Chem, Matter …) | balanced | No *new/novel* as priority claims, Highlights, eTOC, Context & Scale, *Limitations of the study* |
| `elsevier` (J. Power Sources, Nano Energy …) | balanced | Highlights (3–5, each ≤ 85 characters), unreferenced abstract, graphical abstract |
| `acs` (JACS, ACS Nano, ACS Energy Lett. …) | active | No *first/novel/facile*, tense conventions, TOC graphic |
| `rsc` (Chem. Sci., EES, J. Mater. Chem. A …) | balanced | Broader context, UK or US spelling used consistently |
| `wiley` (Adv. Mater., Angew. Chem. …) | passive | Impersonal abstract, third-person ToC text |
| `pnas` | balanced | Significance Statement for non-specialists |
| `ieee` | active | 150–250-word abstract, Index Terms, **contribution list kept** as a list (wording made factual) |
| `acm` | active | CCS concepts, **contribution list kept**, extended-version requirements |
| `generic` | balanced | Shared conventions |

**Field profiles:** `chemistry` · `materials` · `energy` · `life-sciences` · `biomedical` · `physics` · `environmental` · `engineering` · `cs-ai` · `generic`.

- **Disciplinary conventions:** reporting conditions for battery and photovoltaic metrics, causal language by study design, IUPAC nomenclature, IPCC likelihood language, and declarative Results subheadings in the life sciences.
- **Legitimate technical terms are not flagged**, for example *ablation* in surgery, *harness* solar energy, *energy landscape* in physics and ML terms in CS journals.

Sources for every profile, with their verification status, are in [`docs/conventions.md`](docs/conventions.md).

## Quick start

| You use … | Do this |
| --- | --- |
| **Claude Code** | `/plugin marketplace add pjmbatman/conf2journal` → `/plugin install conf2journal@conf2journal` |
| **Claude.ai / Claude desktop app** | Upload the skill folder as a Skill ([details](#claudeai-or-the-claude-desktop-app)) |
| **An MCP client** (Claude Desktop, Cursor …) | `pip install "conf2journal[mcp] @ git+https://github.com/pjmbatman/conf2journal"` |
| **ChatGPT, Gemini or any LLM** | Open the [prompt builder](dist/web/index.html) or copy a [ready-made prompt](dist/prompts/) |
| **The command line** | `pip install git+https://github.com/pjmbatman/conf2journal` |

### Claude Code plugin

```
/plugin marketplace add pjmbatman/conf2journal
/plugin install conf2journal@conf2journal
```

Then ask, for example: *"Rewrite this introduction for Joule (energy field)"* or *"Draft the Results section for JACS from these notes"*. The skill loads the matching profiles, writes the text, and checks and revises its own output with the harness.

### Claude.ai or the Claude desktop app

Zip the skill folder and upload it under *Settings → Capabilities → Skills*:

```bash
cd skills && zip -r conf2journal.zip conf2journal
```

### Any MCP client

```bash
pip install "conf2journal[mcp] @ git+https://github.com/pjmbatman/conf2journal"
```

```json
{
  "mcpServers": {
    "conf2journal": { "command": "conf2journal-mcp" }
  }
}
```

<details>
<summary>Tools, prompts and resources</summary>

| Kind | Name | Purpose |
| --- | --- | --- |
| Tool | `get_style_guide(journal, field, mode, voice, spelling)` | The full system prompt for a target |
| Tool | `check_manuscript(text, source, mode, journal, field)` | Full harness check with a per-feature scorecard |
| Tool | `get_review_rubric` | Rubric for the features that need judgement |
| Tool | `lint_manuscript`, `list_targets`, `list_features` | Register checks only, targets, catalogue |
| Prompt | `rewrite_to_journal`, `draft_manuscript` | Ready-to-use task prompts |
| Resource | `conf2journal://core-rules` | The core rules |

Works with MCP Python SDK 1.x and 2.x.
</details>

### ChatGPT, Gemini and other LLMs

- **🧰 Prompt builder.** Open [`dist/web/index.html`](dist/web/index.html), choose the task, journal, field and voice, and copy the prompt. It is a single file and works offline.
- **📄 Ready-made prompts.** [`rewrite.md`](dist/prompts/rewrite.md) and [`draft.md`](dist/prompts/draft.md). To target a journal or field, append a file from [`journals/`](dist/prompts/journals/) or [`fields/`](dist/prompts/fields/).
- **🤖 Custom GPT, Gemini Gem or Claude Project.** Paste [`custom-instructions.md`](dist/prompts/custom-instructions.md) (under 2,000 characters) as the instructions and upload [`knowledge.md`](dist/prompts/knowledge.md) as knowledge.

### Command line

```bash
pip install git+https://github.com/pjmbatman/conf2journal
```

```bash
# Full check: register + writing quality (+ integrity against the source), with a feature scorecard
conf2journal check rewritten.md --source original.md --journal cell --field energy
```

```bash
# The revise loop with any CLI LLM that reads the prompt on stdin (claude -p, llm, gemini, ollama run …)
conf2journal run intro.md --mode rewrite --journal acs --field chemistry --llm-cmd "claude -p" --review -o intro.journal.md
```

<details>
<summary>More commands</summary>

```bash
# Draft a section from notes
conf2journal run notes.md --mode draft --journal nature --field energy --request "Write the Results section" --llm-cmd "claude -p"

# Rubric prompt for the features that need judgement; the evaluation set
conf2journal review-prompt rewritten.md --source original.md
conf2journal eval --llm-cmd "claude -p" --review

# Register checks only; JSON output and exit status for scripts and CI
conf2journal lint --journal cell --field energy manuscript.md
conf2journal lint --format json --fail-on warning intro.tex

# Print a system prompt; list targets and features
conf2journal prompt --mode rewrite --journal acs --field chemistry > prompt.md
conf2journal prompt --mode draft --journal nature --field materials --voice active --spelling british
conf2journal list
conf2journal features
```

- The checker uses only the Python standard library (Python 3.11 or later).
- Before matching, it masks LaTeX math, `\cite{}` and `\ref{}`, code and URLs.
- Exit status 1 means that a finding at or above the `--fail-on` severity was reported.
</details>

## Repository layout

All style knowledge lives in one place, [`src/conf2journal/data/`](src/conf2journal/data/). [`scripts/build.py`](scripts/build.py) generates everything else from it, and the tests fail if any generated file is out of date.

```
src/conf2journal/data/
├── features.toml        # the feature catalogue: the hub of the harness
├── lexicon.toml         # conference wording, phrasal verbs, templates, symbols, each with alternatives
├── journals/*.toml      # journal profiles (conventions, voice, lint settings, kept features)
├── fields/*.toml        # field profiles
├── core.md, modes/      # purpose and the draft/rewrite procedures
│
├─→ skills/conf2journal/ # Claude Skill (references + vendored checker)
├─→ dist/prompts/        # system prompts, custom instructions, knowledge file
├─→ dist/web/index.html  # offline prompt builder (tested byte-for-byte against Python)
└─→ docs/features.md     # the human-readable catalogue
```

More on the architecture is in [`docs/design.md`](docs/design.md).

## Contributing

Corrections to journal conventions are the most valuable contribution. Please cite the official author guidelines.

1. Edit the TOML under `src/conf2journal/data/`. For a lexicon term, add a test with a positive example and a legitimate technical use that must not be flagged.
2. Run `python scripts/build.py`, then `pytest`.
3. If the corpus is available, run [`validate_linter.py`](research/corpus_study/validate_linter.py) to see how often the new rule fires on real journal articles.

## License

[MIT](LICENSE)
