"""Hand-built pattern lists for the hypothesis-driven features.

Every feature is (name, category, description, regex). Regexes are applied to
sentences (case-insensitive unless the pattern sets (?-i)). Matching is on the
cleaned prose in which citations are "[CIT]", inline maths "[MATH]" and display
equations "[EQ]".
"""
import re

# ------------------------------------------------------------------ helpers
IRREG = {
    "find": ["found"], "come": ["came"], "build": ["built"], "give": ["gave", "given"],
    "take": ["took", "taken"], "make": ["made"], "break": ["broke", "broken"],
    "bring": ["brought"], "lay": ["laid"], "hold": ["held"], "go": ["went", "gone", "goes"],
    "stand": ["stood"], "run": ["ran"], "keep": ["kept"], "leave": ["left"],
    "speed": ["sped"], "show": ["shown", "showed"], "dive": ["dove", "dived"], "get": ["got", "gotten"],
    "set": [], "put": [], "cut": [], "shed": [], "think": ["thought"], "pay": ["paid"],
    "draw": ["drew", "drawn"], "seek": ["sought"],
}
DOUBLE = {"set", "put", "cut", "pin", "plug", "step", "run", "stem", "sum", "get",
          "shed", "drop", "zoom", "kick", "roll"}  # zoom/kick/roll: harmless


def forms(verb):
    out = {verb}
    out.update(IRREG.get(verb, []))
    if verb.endswith("y") and verb[-2] not in "aeiou":
        out.update({verb[:-1] + "ies", verb[:-1] + "ied", verb + "ing"})
    elif verb.endswith("e"):
        out.update({verb + "s", verb + "d", verb[:-1] + "ing"})
    elif verb in DOUBLE and verb not in ("zoom", "kick", "roll"):
        out.update({verb + "s", verb + verb[-1] + "ing"})
        if verb not in IRREG or IRREG[verb] == []:
            if verb in ("pin", "plug", "step", "stem", "sum", "drop"):
                out.add(verb + verb[-1] + "ed")
    elif verb.endswith(("s", "sh", "ch", "x")):
        out.update({verb + "es", verb + "ed", verb + "ing"})
    else:
        out.update({verb + "s", verb + "ed", verb + "ing"})
    if verb in IRREG:
        for bad in (verb + "ed", verb + "d"):
            if bad not in IRREG[verb]:
                out.discard(bad)
    if verb == "go":
        out.discard("gos")
    return sorted(out, key=len, reverse=True)


def pv(phrase, gap=False):
    """Regex for a multi-word verb; first word is inflected.  gap=True allows a
    short pronoun object between verb and particle (figure it out)."""
    words = phrase.split()
    head = "(?:" + "|".join(forms(words[0])) + ")"
    rest = r"\s+".join(re.escape(w) for w in words[1:])
    if gap:
        return rf"\b{head}(?:\s+(?:it|them|this|that|these|those|him|her))?\s+{rest}\b"
    return rf"\b{head}\s+{rest}\b"


# (phrasal / multi-word verb, single-verb counterpart)
PHRASAL = [
    ("find out", "determine, establish", True), ("figure out", "determine, resolve", True),
    ("come up with", "devise, propose", False), ("look into", "investigate, examine", False),
    ("look at", "examine, consider", False), ("carry out", "perform, conduct", True),
    ("set up", "establish, configure", True), ("point out", "note, indicate", True),
    ("rule out", "exclude", True), ("build on", "extend", False),
    ("build upon", "extend", False), ("boil down to", "reduce to", False),
    ("end up", "eventually (verb)", False), ("turn out", "prove (to be)", False),
    ("give rise to", "produce, cause", False), ("account for", "explain, represent", False),
    ("break down", "decompose", True), ("bring about", "cause, effect", False),
    ("make up", "constitute, comprise", False), ("take into account", "consider", False),
    ("take advantage of", "exploit, use", False), ("scale up", "increase, enlarge", True),
    ("speed up", "accelerate", True), ("slow down", "decelerate, retard", True),
    ("sum up", "summarize", True), ("narrow down", "restrict", True),
    ("pin down", "determine precisely", True), ("single out", "isolate", True),
    ("spell out", "specify", True), ("lay out", "describe, set out", True),
    ("kick off", "begin", True), ("roll out", "deploy", True), ("open up", "enable, create", True),
    ("zoom in", "focus on", False), ("dive into", "examine", False), ("delve into", "examine", False),
    ("fill in", "complete", True), ("filter out", "remove, exclude", True),
    ("leave out", "omit", True), ("cut off", "truncate", True), ("wipe out", "eliminate", True),
    ("give up", "abandon", True), ("work out", "derive, solve", True), ("plug in", "substitute", True),
    ("put forward", "propose", False), ("look for", "seek", False),
    ("keep track of", "monitor, record", False), ("get rid of", "eliminate", False),
    ("shed light on", "clarify, elucidate", False), ("come into play", "become relevant", False),
    ("stem from", "originate in, arise from", False), ("go beyond", "exceed, extend", False),
    ("stand out", "be distinctive", False), ("show up", "appear", False),
    ("bring together", "combine", True), ("draw on", "use", False), ("pay attention to", "consider", False),
    ("think of", "regard, consider", False), ("go through", "undergo, examine", False),
    ("come from", "originate, derive", False), ("make use of", "use", False),
]

LATINATE = ["determine", "investigate", "examine", "perform", "conduct", "establish",
            "exclude", "extend", "elucidate", "evaluate", "assess", "obtain", "identify",
            "demonstrate", "observe", "reveal", "constitute", "comprise", "accelerate",
            "eliminate", "omit", "propose", "attribute", "ascribe", "facilitate", "utilize"]


def lat_re(v):
    return rf"\b(?:{'|'.join(forms(v))})\b"


# ---------------------------------------------------------------- features
F = []


def feat(name, cat, desc, rx):
    F.append((name, cat, desc, rx))


# contrastive / rhetorical templates
feat("not_X_but_Y", "contrastive template", "not X but Y (excluding 'not only ... but also')",
     r"\bnot\s+(?!only\b)(?:[\w\-\[\]]+\s+){0,5}?[\w\-\[\]]+,?\s+but\s+(?!also\b)")
feat("not_only_but_also", "contrastive template", "not only ... (but also)", r"\bnot only\b")
feat("comma_not_Y", "contrastive template", "', not Y' corrective apposition", r",\s+not\s+(?!only\b|significantly\b|shown\b|necessarily\b)(?:a |an |the |just |merely |simply )?[a-z]")
feat("rather_than", "contrastive template", "rather than", r"\brather than\b")
feat("instead_of", "contrastive template", "instead of", r"\binstead of\b")
feat("Instead_initial", "contrastive template", "sentence-initial 'Instead,'", r"^\s*instead\s*,")
feat("beyond", "contrastive template", "beyond (any use)", r"\bbeyond\b")
feat("go_beyond", "contrastive template", "go/goes/going beyond", r"\b(?:go|goes|going|went|gone)\s+beyond\b")
feat("more_than_just", "contrastive template", "more than just / merely", r"\bmore than (?:just|merely|simply)\b")
feat("not_just", "contrastive template", "not just / not merely / not simply", r"\bnot (?:just|merely|simply)\b")
feat("alike", "contrastive template", "'X and Y alike'", r"\balike\b")
feat("whether_or", "contrastive template", "whether ... or", r"\bwhether\b[^.;]{1,80}?\bor\b")
feat("the_key_is", "rhetorical template", "the key (idea/insight/challenge) is", r"\b(?:the|a|our|one) key (?:idea|insight|observation|challenge|question|difference|ingredient|component|to)\b|\bthe key is\b")
feat("key_insight", "rhetorical template", "(key|core|main) insight/idea", r"\b(?:key|core|main|central|crucial) (?:insight|idea|intuition)\b")
feat("this_means_that", "rhetorical template", "this means (that)", r"\b(?:this|that|which) means\b")
feat("in_other_words", "rhetorical template", "in other words", r"\bin other words\b")
feat("put_simply", "rhetorical template", "put simply / simply put / put differently", r"\b(?:put simply|simply put|put differently|stated differently|to put it)\b")
feat("in_short", "rhetorical template", "in short / in a nutshell", r"\bin (?:short|a nutshell|brief)\b")
feat("to_this_end", "rhetorical template", "to this end", r"\bto this end\b")
feat("in_doing_so", "rhetorical template", "in doing so / by doing so", r"\b(?:in|by) doing so\b")
feat("that_is", "rhetorical template", "', that is,' / 'That is,'", r"(?:^|,\s*)that is,")
feat("rhetorical_question", "rhetorical template", "sentence ending with '?'", r"\?\s*(?:\[CIT\])?\s*$")
feat("note_that", "rhetorical template", "Note that / It is worth noting / notice that", r"\b(?:note that|it is worth noting|it is worth mentioning|notice that|it should be noted)\b")
feat("recall_consider_let", "rhetorical template", "imperatives: Recall/Consider/Let/Suppose (sentence-initial)", r"^\s*(?:recall|consider|let|suppose|assume|observe|imagine)\b")
feat("intuitively", "rhetorical template", "intuitively", r"\bintuitive(?:ly)?\b")
feat("concretely", "rhetorical template", "concretely", r"\bconcretely\b")
feat("simple_yet", "promotional", "simple yet effective / simple but powerful", r"\bsimple(?:,)? (?:yet|but|and) (?:effective|powerful|efficient)\b")

# connectives (sentence-initial or anywhere)
for nm, rx in [
    ("notably", r"\bnotably\b"), ("importantly", r"\bimportantly\b"), ("crucially", r"\bcrucially\b"),
    ("interestingly", r"\binterestingly\b"), ("remarkably", r"\bremarkably\b"), ("surprisingly", r"\bsurprisingly\b"),
    ("strikingly", r"\bstrikingly\b"), ("specifically", r"\bspecifically\b"), ("in_particular", r"\bin particular\b"),
    ("indeed", r"\bindeed\b"), ("in_fact", r"\bin fact\b"), ("namely", r"\bnamely\b"),
    ("thus", r"\bthus\b"), ("therefore", r"\btherefore\b"), ("hence", r"\bhence\b"),
    ("consequently", r"\bconsequently\b"), ("accordingly", r"\baccordingly\b"),
    ("moreover", r"\bmoreover\b"), ("furthermore", r"\bfurthermore\b"), ("in_addition", r"\bin addition\b"),
    ("additionally", r"\badditionally\b"), ("however", r"\bhowever\b"), ("nevertheless", r"\bnevertheless\b"),
    ("nonetheless", r"\bnonetheless\b"), ("whereas", r"\bwhereas\b"), ("although", r"\balthough\b"),
    ("while", r"\bwhile\b"), ("in_contrast", r"\bin contrast\b|\bby contrast\b"),
    ("on_the_other_hand", r"\bon the other hand\b"), ("conversely", r"\bconversely\b"),
    ("similarly", r"\bsimilarly\b"), ("overall", r"\boverall\b"),
    ("taken_together", r"\btaken together\b|\bcollectively\b|\baltogether\b"),
    ("to_summarize", r"\b(?:to summarize|in summary|to sum up|in conclusion|to conclude)\b"),
    ("as_such", r"\bas such\b"), ("first_second", r"^\s*(?:first|second|third|firstly|secondly|lastly)\s*,"),
    ("finally", r"\bfinally\b"), ("then_initial", r"^\s*then\b"),
]:
    feat(nm, "connective / stance adverb", nm.replace("_", " "), rx)

# hedges and boosters
HEDGES = {
    "may": r"\bmay\b", "might": r"\bmight\b", "could": r"\bcould\b", "possibly": r"\bpossibl[ey]\b",
    "likely": r"\blikely\b", "unlikely": r"\bunlikely\b", "probably": r"\bprobabl[ey]\b", "perhaps": r"\bperhaps\b",
    "presumably": r"\bpresumably\b", "suggest": r"\bsuggest(?:s|ed|ing)?\b", "indicate": r"\bindicat(?:e|es|ed|ing)\b",
    "appear_to": r"\bappear(?:s|ed)? to\b", "seem": r"\bseem(?:s|ed)?\b", "potentially": r"\bpotential(?:ly)?\b",
    "tend_to": r"\btend(?:s|ed)? to\b", "approximately": r"\bapproximately\b", "relatively": r"\brelatively\b",
    "partially": r"\bpartially\b|\bpartly\b", "to_some_extent": r"\bto (?:some|a certain|a large) extent\b",
    "putative": r"\bputative(?:ly)?\b", "consistent_with": r"\bconsistent with\b",
}
HEDGE_LABELS = {"potentially": "potential(ly) (includes electrochemical 'potential')", "possibly": "possible / possibly",
                "probably": "probable / probably", "partially": "partially / partly", "seem": "seem(s/ed)",
                "suggest": "suggest(s/ed/ing)", "indicate": "indicate(s/d/ing)"}
for k, v in HEDGES.items():
    feat("hedge_" + k, "hedge", HEDGE_LABELS.get(k, k.replace("_", " ")), v)
BOOSTERS = {
    "clearly": r"\bclear(?:ly)?\b", "obviously": r"\bobvious(?:ly)?\b", "certainly": r"\bcertainly\b",
    "significantly": r"\bsignificant(?:ly)?\b", "substantially": r"\bsubstantial(?:ly)?\b",
    "dramatically": r"\bdramatic(?:ally)?\b", "drastically": r"\bdrastic(?:ally)?\b",
    "considerably": r"\bconsiderabl[ey]\b", "greatly": r"\bgreatly\b", "vastly": r"\bvast(?:ly)?\b",
    "highly": r"\bhighly\b", "strongly": r"\bstrong(?:ly)?\b", "consistently": r"\bconsistent(?:ly)?\b(?! with)",
    "always": r"\balways\b", "never": r"\bnever\b", "effectively": r"\beffective(?:ly)?\b",
    "superior": r"\bsuperior\b", "outperform": r"\boutperform(?:s|ed|ing)?\b",
    "state_of_the_art": r"\bstate[- ]of[- ]the[- ]art\b|\bSOTA\b", "novel": r"\bnovel\b",
    "first_to": r"\b(?:the first|for the first time)\b", "best_of_our_knowledge": r"\bto (?:the best of )?our knowledge\b",
    "unprecedented": r"\bunprecedented\b", "impressive": r"\bimpressive(?:ly)?\b",
    "powerful": r"\bpowerful\b", "robust": r"\brobust(?:ly|ness)?\b", "efficient": r"\befficient(?:ly)?\b",
    "extensive": r"\bextensive(?:ly)?\b", "comprehensive": r"\bcomprehensive(?:ly)?\b",
    "promising": r"\bpromising\b", "competitive": r"\bcompetitive\b", "principled": r"\bprincipled\b",
    "seamless": r"\bseamless(?:ly)?\b", "elegant": r"\belegant(?:ly)?\b", "crucial": r"\bcrucial\b",
    "critical": r"\bcritical(?:ly)?\b", "key_adj": r"\bkey\b", "essential": r"\bessential(?:ly)?\b",
    "fundamental": r"\bfundamental(?:ly)?\b", "pivotal": r"\bpivotal\b", "vital": r"\bvital\b",
    "challenging": r"\bchalleng(?:e|es|ing)\b", "simple": r"\bsimpl(?:e|y)\b",
}
BOOSTER_LABELS = {
    "clearly": "clear(ly)", "significantly": "significant(ly), all uses", "substantially": "substantial(ly)",
    "dramatically": "dramatic(ally)", "drastically": "drastic(ally)", "vastly": "vast(ly)",
    "strongly": "strong(ly)", "consistently": "consistent(ly) (not 'consistent with')",
    "effectively": "effective(ly)", "first_to": "the first / for the first time (includes ordinal uses)",
    "best_of_our_knowledge": "to (the best of) our knowledge", "robust": "robust(ly/ness)",
    "efficient": "efficient(ly)", "extensive": "extensive(ly)", "comprehensive": "comprehensive(ly)",
    "key_adj": "key (adjective)", "simple": "simple / simply", "challenging": "challenge(s) / challenging",
    "critical": "critical(ly)", "essential": "essential(ly)", "fundamental": "fundamental(ly)",
    "state_of_the_art": "state of the art / SOTA", "outperform": "outperform(s/ed/ing)",
}
for k, v in BOOSTERS.items():
    feat("boost_" + k, "booster / promotional", BOOSTER_LABELS.get(k, k.replace("_", " ")), v)

# dynamic / promotional verbs and LLM-associated vocabulary
DYN = ["leverage", "utilize", "unlock", "empower", "harness", "boost", "tackle", "bridge",
       "enable", "facilitate", "unleash", "streamline", "revolutionize", "pave", "foster",
       "elevate", "amplify", "navigate", "underscore", "showcase", "delve", "highlight",
       "address", "mitigate", "alleviate", "overcome", "exploit", "push", "inspire", "motivate"]
for v in DYN:
    feat("verb_" + v, "dynamic verb", v, lat_re(v))
feat("verb_bridge_the_gap", "dynamic verb", "bridge the gap", r"\bbridg(?:e|es|ed|ing) (?:the|this) gap\b")
feat("verb_pave_the_way", "dynamic verb", "pave the way", r"\bpav(?:e|es|ed|ing) the way\b")

# informal register, idioms and metaphors
INFORMAL = {
    "get": r"\b(?:get|gets|got|gotten|getting)\b", "a_lot": r"\ba lot\b|\blots of\b", "huge": r"\bhuge(?:ly)?\b",
    "big": r"\bbig(?:ger|gest)?\b", "really": r"\breally\b", "very": r"\bvery\b", "just_adv": r"\bjust\b",
    "simply_adv": r"\bsimply\b", "thing": r"\bthings?\b", "basically": r"\bbasically\b",
    "naive": r"\bna[iï]ve(?:ly)?\b", "vanilla": r"\bvanilla\b", "toy": r"\btoy\b",
    "off_the_shelf": r"\boff[- ]the[- ]shelf\b", "plug_and_play": r"\bplug[- ]and[- ]play\b",
    "on_the_fly": r"\bon[- ]the[- ]fly\b", "out_of_the_box": r"\bout[- ]of[- ]the[- ]box\b",
    "for_free": r"\bfor free\b", "under_the_hood": r"\bunder the hood\b", "sweet_spot": r"\bsweet spot\b",
    "rule_of_thumb": r"\brule of thumb\b", "bottleneck": r"\bbottlenecks?\b", "landscape": r"\blandscapes?\b",
    "recipe": r"\brecipes?\b", "knob": r"\bknobs?\b", "black_box": r"\bblack[- ]box\b",
    "holy_grail": r"\bholy grail\b|\bsilver bullet\b|\bgame[- ]chang", "in_the_wild": r"\bin the wild\b",
    "contraction": r"\b\w+(?:n't|'re|'ve|'ll|'d)\b|\b(?:it's|that's|let's|there's|here's|what's)\b",
}
for k, v in INFORMAL.items():
    feat("inf_" + k, "informal / idiom / metaphor", k.replace("_", " "), v)

# prepositional verbs and complex prepositions (not idiomatic, but register-sensitive)
for nm, rx in [
    ("focus_on", r"\bfocus(?:es|ed|ing)? on\b"), ("rely_on", r"\brel(?:y|ies|ied|ying) on\b"),
    ("depend_on", r"\bdepend(?:s|ed|ing)? on\b"), ("based_on", r"\bbased on\b"),
    ("lead_to", r"\b(?:lead|leads|led|leading) to\b"), ("result_in", r"\bresult(?:s|ed|ing)? in\b"),
    ("consist_of", r"\bconsist(?:s|ed|ing)? of\b"), ("refer_to", r"\brefer(?:s|red|ring)? to\b"),
    ("contribute_to", r"\bcontribut(?:e|es|ed|ing) to\b"), ("compared_with", r"\bcompared (?:with|to)\b"),
    ("associated_with", r"\bassociated with\b"), ("attributed_to", r"\battributed to\b"),
    ("due_to", r"\bdue to\b"), ("in_order_to", r"\bin order to\b"), ("such_as", r"\bsuch as\b"),
    ("as_well_as", r"\bas well as\b"), ("in_terms_of", r"\bin terms of\b"),
    ("with_respect_to", r"\bwith respect to\b"), ("in_the_presence_of", r"\bin the (?:presence|absence) of\b"),
    ("as_a_function_of", r"\bas a function of\b"), ("in_response_to", r"\bin response to\b"),
    ("in_line_with", r"\bin (?:line|agreement|accordance) with\b"),
]:
    feat("prep_" + nm, "prepositional verb / complex preposition", nm.replace("_", " "), rx)

# self-mention and self-reference
feat("self_this_paper", "self-reference", "this/our paper", r"\b(?:this|our|the present) paper\b")
feat("self_this_work", "self-reference", "this/our work", r"\b(?:this|our|the present) work\b")
feat("self_this_study", "self-reference", "this/our/the present study", r"\b(?:this|our|the present|the current) study\b")
feat("self_our_method", "self-reference", "our method/approach/framework/model/algorithm", r"\bour (?:proposed )?(?:method|approach|framework|model|algorithm|technique|pipeline|system|architecture)s?\b")
feat("self_the_proposed", "self-reference", "the proposed X", r"\bthe proposed\b")
feat("self_we_call", "self-reference", "which we call/dub/term/name; dubbed; coined", r"\b(?:we|which we) (?:call|dub|term|name|refer to as|coin)\b|\bdubbed\b|\bcoined\b")
feat("self_ours", "self-reference", "(ours) / Ours", r"\bours\b")
feat("here_we", "self-reference", "Here(,) we", r"\bhere,? we\b")
feat("in_this_paper_we", "self-reference", "In this paper/work/study(,) we", r"\bin this (?:paper|work|study|article|report),? we\b")

# cross-references
feat("xref_appendix", "cross-reference", "Appendix mentions", r"\bappendix\b|\bappendices\b|\bApp\.\s")
feat("xref_section", "cross-reference", "Section/Sec. N", r"\b(?:section|sec\.|§)\s*\d")
feat("xref_supplementary", "cross-reference", "Supplementary / SI mentions", r"\bsupplementary\b|\bsupporting information\b|\bESI\b|\bSI\b(?!-)")
feat("xref_figure", "cross-reference", "Fig./Figure N", r"\b(?:fig\.?|figs\.?|figure|figures)\s*\d")
feat("xref_table", "cross-reference", "Table N", r"\btables?\s*\d")
feat("xref_equation", "cross-reference", "Eq./Equation N", r"\b(?:eq\.?|eqs\.?|equation)\s*\(?\d")

# punctuation / symbols (counted per occurrence)
SYMBOLS = {
    "em_dash": r"—(?!\s?(?:figure supplement|source data|video))", "spaced_en_dash": r"\s–\s", "en_dash_range": r"\d\s?–\s?\d",
    "double_hyphen": r"(?<!-)--(?!-)", "colon": r":(?!\d)", "semicolon": ";", "paren_open": r"\(",
    "eg": r"\be\.\s?g\.", "ie": r"\bi\.\s?e\.", "etc": r"\betc\.", "vs": r"\bvs\.?(?=\s)|\bversus\b",
    "wrt": r"\bw\.r\.t\.", "cf": r"\bcf\.", "tilde_approx": r"~\s?\d|∼\s?\d", "approx_sign": "≈",
    "times_multiplier": r"\d(?:\.\d+)?\s?[×x](?![\w\d])", "arrow": r"[→←↑↓⇒⇐↔]", "ampersand": "&",
    "slash_or": r"(?<![./\w])[a-z]{2,}/[a-z]{2,}\b(?![./])", "and_or": r"\band/or\b", "percent_sign": "%",
    "percent_word": r"\bper ?cent\b", "exclamation": r"!(?!\[)", "question_mark": r"\?",
    "quoted_term": r"[“\"‘][^”\"’]{1,40}[”\"’]", "ellipsis": r"\.\.\.|…", "checkmark": "✓",
    "et_al": r"\bet al\.", "pm_sign": "±",
}

SYMBOL_LABELS = {
    "em_dash": "em dash —", "spaced_en_dash": "spaced en dash ' – ' (parenthetical)", "en_dash_range": "en dash in numeric range (20–40)",
    "double_hyphen": "double hyphen --", "colon": "colon (not ratio)", "semicolon": "semicolon", "paren_open": "opening parenthesis",
    "eg": "e.g.", "ie": "i.e.", "etc": "etc.", "vs": "vs. / versus", "wrt": "w.r.t.", "cf": "cf.",
    "tilde_approx": "~ before a number (approximately)", "approx_sign": "≈", "times_multiplier": "number + × / x (3×, 10x)",
    "arrow": "arrows → ← ↑ ↓ ⇒", "ampersand": "&", "slash_or": "word/word slash (and/or sense)", "and_or": "and/or",
    "percent_sign": "% sign", "percent_word": "per cent / percent", "exclamation": "exclamation mark",
    "question_mark": "question mark", "quoted_term": "quoted short term (scare quotes)", "ellipsis": "ellipsis",
    "checkmark": "✓", "et_al": "et al. in running text", "pm_sign": "± sign",
}
