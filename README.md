# conf2journal

**Make LLMs write manuscripts in the register of traditional science journals, not ML conference papers.**

[한국어 README](README.ko.md)

Ask Claude, Gemini or ChatGPT to write a paper and you usually get the register of NeurIPS or ICML: "We propose ...", short punchy sentences, "Crucially," and "Remarkably,", *leverage*, *unlock* and *bridge*, a bulleted list of contributions at the end of the introduction, metaphors and catchy method names. That register does not suit Elsevier, RSC, ACS, Wiley, Nature, Science or Cell Press journals, so researchers end up rewriting the style by hand.

conf2journal is a **harness** for writing in journal register with any LLM:

1. **A feature catalogue** ([`docs/features.md`](docs/features.md)): 62 features in 14 dimensions and three families, each tied where possible to rates measured in real papers (see [Evidence](#evidence)).
   - **Register**: what separates conference from journal style. It covers stance, agency, sentence architecture, vocabulary, phrase templates such as "not X but Y" and "not only… but also", phrasal verbs such as *find out* vs *determine*, symbols and typography, section architecture, heading and title style, and evidence reporting.
   - **Writing quality**: basic craft in any register. It covers cohesion between paragraphs and between sections, repetition and near-duplicate sentences, concision, and consistency of terms, abbreviations, spelling and units, plus clarity.
   - **Integrity**: numbers, citations and cross-references must stay unchanged, and nothing may be invented.

   Each feature records the conference habit, the journal convention, a rule, examples, how it varies by journal or field, and how it is checked.
2. **Prompts generated from the catalogue**, which tell the model to **draft** in journal register or to **rewrite** into it.
3. **Checks mapped to the catalogue.** 145 deterministic rules (94 lexicon entries with 305 patterns, plus 51 structural, quality and integrity rules), a source-vs-output integrity comparison, and an LLM review rubric for features that need judgement. Results come back as a per-feature scorecard.
4. **A loop**: generate → check → feed the findings back → revise, with any LLM (`conf2journal run --llm-cmd "claude -p"`). An evaluation set covers several fields.

| Conference register | Journal register |
| --- | --- |
| Lithium-metal anodes promise a dramatic leap in energy density. But there's a catch: dendrites. Dendrites short the cell. Cells fail. | Lithium-metal anodes are regarded as a route to substantially higher energy density than graphite-based anodes, because lithium metal has a high theoretical specific capacity and a low electrochemical potential [CITATION NEEDED]. Their practical use, however, is limited by the growth of lithium dendrites, which can penetrate the separator and cause internal short circuits [CITATION NEEDED]. |
| Remarkably, FluoroShield boosts Coulombic efficiency to 99.6% and enables 800 cycles at 3 mA cm−2, an unprecedented result that paves the way for next-generation batteries. | With this additive, the Coulombic efficiency reached 99.6%, and cells were cycled for 800 cycles at 3 mA cm−2 [AUTHOR: specify areal capacity, electrolyte volume, temperature and capacity retention]. |
| Our contributions are as follows: • We propose FluoroShield, the first additive that ... | Here, we report an electrolyte additive, FluoroShield, that undergoes in situ fluorination to form a LiF-rich interphase ... |

The full example is in [`examples/`](examples/). The linter reports 4 errors, 15 warnings and 13 info findings on the left-hand text and none on the right-hand text.

## What it does and does not do

- It makes the phenomenon, material or result the subject of the sentence, states causal and conditional links explicitly, calibrates verbs to the evidence (*demonstrate*, *indicate*, *suggest*, *may*), structures introductions as a funnel from broad context to the specific gap, and replaces metaphors and coined terms with standard terminology.
- It does **not** force the passive voice. Nature Portfolio advises the active voice ("we performed the experiment ..."), and the ACS Style Guide recommends it when it is more direct. Others ask for an impersonal style (the Wiley Advanced portfolio wants abstracts without "we"). Voice is an option (`active`, `balanced`, `passive`) with a default for each journal.
- It **never changes the science**. Data, numbers, units, statistics, citations and the scope of claims stay as they are. Missing information is marked with placeholders such as `[CITATION NEEDED]` and is never invented. Claims may be weakened to match the evidence but are never strengthened.
- It does not handle reference styles or templates.

## Evidence

The catalogue started from style guides and from the habits LLMs show when they write papers. It was then checked against a corpus of human-written text: 63 NeurIPS, ICML and ICLR main-track papers from 2023 to 2025 (265,000 words), and 74 open-access articles from 2019 to 2022 in 17 chemistry, materials, energy, life-science, biomedical and CS journals (367,000 words). The method, the document list and the full tables are in [`research/corpus_study/`](research/corpus_study/).

- **The largest differences.**
  - Tense: *was/were* occurs 6.9 times per 10,000 words in conference papers and 157 times in journal articles. After *we*, 6% of verbs are past tense in conference papers and 63% in journal articles.
  - Self-reference: *our method/approach/framework* occurs 18.0 vs 0.95 times per 10,000 words.
  - Cross-references: *Appendix* occurs 15.7 vs 0.06 times, against *Supplementary* 0.9 vs 18.2.
  - Formatting: bold run-in paragraph labels appear in 71% of conference papers and 3% of journal articles. A Related Work section appears in 73% vs 0%, and Title Case headings in 69% vs 17%.
  - Length: mean sentence length is 21 vs 26 words, and paragraphs are 93 vs 144 words.
- **What the corpus changed.** It added the rules for tense, *our method*, *this paper* and *propose*, appendix and section pointers, *Let/Consider/Specifically* openers, and Title Case headings. Rules that turned out to be over-corrections were relaxed:
  - Journals use more `~`, `×`, `%`, `±` and en-dash ranges than conference papers, so these symbols are allowed. Only shorthand such as *w.r.t.* and comparisons such as *2x faster* are flagged.
  - *Not X but Y* and *not only … but also* are equally rare in both human corpora, so one use is fine. Only repeated use, an LLM habit, is flagged.
  - Em dashes, sentence-initial *This/These*, *However* and *may* do not differ between the corpora and are not removed.
  - *We* appears in 95% of journal articles. It is capped at about one sentence in seven, not removed.
- **Validation of the checker.** All rules were run on the same corpus ([`linter_validation.md`](research/corpus_study/linter_validation.md)).
  - The median conference paper receives 236 register findings per 10,000 words and the median journal article 70. The two distributions do not overlap (AUC 1.00).
  - Every register rule that fired on many journal articles was examined, and the false positives found were fixed and covered by regression tests. Examples: *VO2 is*, *Fig. 4h*, *0.2 V vs SCE*, *5% (w/v)*, *super P* and *clearly visible*.

## Targets

A target is a **journal profile** plus a **field profile**. Run `conf2journal list` for aliases (for example `joule` → `cell`, `jacs` → `acs`, `batteries` → `energy`).

| Journal profiles | Default voice | Key conventions encoded |
| --- | --- | --- |
| `nature` (Nature, Nature Communications, Nature Energy, ...) | active | accessible to non-specialists, jargon avoided, "Here we show" summary paragraph, OED spelling, no effusive language |
| `science` (Science, Science Advances) | balanced | 100–125-word abstract, short introduction then scope statement, no claims of priority or future work |
| `cell` (Cell, Joule, Chem, Matter, ...) | balanced | no "new" or "novel" as priority claims, Highlights, eTOC blurb, Context & Scale, *Limitations of the study* |
| `elsevier` (Journal of Power Sources, Nano Energy, ...) | balanced | Highlights (3–5 × 85 characters), unreferenced abstract, graphical abstract |
| `acs` (JACS, ACS Nano, ACS Energy Letters, ...) | active | no "first" or "novel" in titles or as claims, avoid "facile", tense conventions, TOC graphic |
| `rsc` (Chemical Science, EES, J. Mater. Chem. A, ...) | balanced | Broader context, UK or US spelling used consistently |
| `wiley` (Advanced Materials, Angewandte, ...) | passive | impersonal abstract, third-person ToC text |
| `pnas` | balanced | Significance Statement for non-specialists |
| `ieee` | active | 150–250-word abstract without abbreviations, Index Terms, contribution list kept as a list (wording made factual) |
| `acm` | active | CCS concepts, contribution list kept as a list (wording made factual), extended-version requirements |
| `generic` | balanced | shared conventions |

Field profiles: `chemistry`, `materials`, `energy`, `life-sciences`, `biomedical`, `physics`, `environmental`, `engineering`, `cs-ai`, `generic`. They encode disciplinary conventions, for example reporting conditions for battery and photovoltaic metrics, causal language by study design in biology and medicine, IUPAC nomenclature, and IPCC likelihood language. They also say which listed words are legitimate technical terms in the field: *ablation* in surgery, *harness* solar energy, *energy landscape*, and ML jargon in CS journals. The `cs-ai` field, like the `ieee` and `acm` journals, keeps the contribution list.

Each profile lists its sources. See [`docs/conventions.md`](docs/conventions.md) for the evidence and its verification status.

## Use it with ...

### Claude Code (plugin)

```
/plugin marketplace add pjmbatman/conf2journal
/plugin install conf2journal@conf2journal
```

Then ask, for example: *"Rewrite this introduction for Joule (energy field)"* or *"Draft the Results section for JACS from these notes"*. The skill loads the matching profiles and checks its output with the linter.

### Claude.ai or the Claude desktop app (Skill)

Zip the skill folder and upload it under *Settings → Capabilities → Skills*:

```bash
cd skills && zip -r conf2journal.zip conf2journal
```

### Any MCP client (Claude Desktop, Cursor, ...)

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

Tools: `list_targets`, `get_style_guide(journal, field, mode, voice, spelling)`, `check_manuscript(text, source, mode, journal, field)` (the full harness check with scorecard), `get_review_rubric`, `list_features` and `lint_manuscript`. Prompts: `rewrite_to_journal` and `draft_manuscript`. Resource: `conf2journal://core-rules`. The server works with MCP Python SDK 1.x and 2.x.

### ChatGPT, Gemini and other LLMs (system prompt)

- **Prompt builder:** open [`dist/web/index.html`](dist/web/index.html) in a browser, choose the task, journal, field and voice, and copy the prompt. It is a single file and works offline; it can also be served with GitHub Pages.
- **Ready-made prompts:** [`dist/prompts/rewrite.md`](dist/prompts/rewrite.md) and [`dist/prompts/draft.md`](dist/prompts/draft.md) are generic prompts. To target a journal or field, append a file from `dist/prompts/journals/` or `dist/prompts/fields/`.
- **Custom GPT, Gemini Gem or Claude Project:** paste [`custom-instructions.md`](dist/prompts/custom-instructions.md) (under 2,000 characters) as instructions and upload [`knowledge.md`](dist/prompts/knowledge.md) as knowledge.

### Command line and harness

```bash
pip install git+https://github.com/pjmbatman/conf2journal

# full check: register + writing quality (+ integrity against the source), with a feature scorecard
conf2journal check rewritten.md --source original.md --journal cell --field energy

# the loop with any CLI LLM (prompt on stdin, reply on stdout): claude -p, llm -m gpt-4o, gemini, ollama run ...
conf2journal run intro.md --mode rewrite --journal acs --field chemistry --llm-cmd "claude -p" --review -o intro.journal.md
conf2journal run notes.md --mode draft --journal nature --field energy --request "Write the Results section" --llm-cmd "claude -p"

# rubric prompt for features that need judgement; the evaluation set
conf2journal review-prompt rewritten.md --source original.md
conf2journal eval --llm-cmd "claude -p" --review

conf2journal lint --journal cell --field energy manuscript.md      # register checks only
conf2journal lint --format json --fail-on warning intro.tex        # for scripts and CI
conf2journal prompt --mode rewrite --journal acs --field chemistry > prompt.md
conf2journal prompt --mode draft --journal nature --field materials --voice active --spelling british
conf2journal list
```

The linter uses only the Python standard library (Python 3.11 or later). Before matching, it masks LaTeX math, `\cite{}` and `\ref{}`, code and URLs. Exit status 1 means a finding at or above the `--fail-on` severity was reported.

## How it works

All style knowledge lives in [`src/conf2journal/data/`](src/conf2journal/data/) as Markdown and TOML:

- `features.toml`: the feature catalogue, the hub of the harness
- `core.md`: the purpose of the rules
- `modes/draft.md` and `modes/rewrite.md`: task procedures
- `lexicon.toml`: about 90 patterns (conference-register wording, phrasal verbs, phrase templates, symbols, wordiness), each with alternatives and a severity
- `journals/*.toml` and `fields/*.toml`: profiles

[`scripts/build.py`](scripts/build.py) generates the Claude Skill references, the prompts, the knowledge file and the web builder from this one source. The tests fail if any generated file is out of date, and they check that the browser builder produces the same prompts as the Python implementation. See [`docs/design.md`](docs/design.md).

## Contributing

Corrections to journal conventions are the most valuable contribution. Please cite the official author guidelines. To add a journal, field or lexicon term:

1. Edit the TOML under `src/conf2journal/data/`. For a lexicon term, add a test with a positive example and a legitimate technical use that must not be flagged.
2. Run `python scripts/build.py`, then `pytest`.

## License

MIT
