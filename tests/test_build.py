import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conf2journal.compose import build_prompt

ROOT = Path(__file__).resolve().parents[1]


def test_generated_files_are_up_to_date():
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py"), "--check"],
                            capture_output=True, text=True)
    assert result.returncode == 0, "run 'python scripts/build.py':\n" + result.stdout


def test_skill_runner_works_without_install():
    result = subprocess.run(
        [sys.executable, "-I", str(ROOT / "skills" / "conf2journal" / "scripts" / "c2j.py"), "lint",
         "--fail-on", "never", "--format", "json", str(ROOT / "examples" / "battery-intro.conference.md")],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["counts"]["error"] >= 1


def test_custom_instructions_fit_custom_gpt_limit():
    text = (ROOT / "dist" / "prompts" / "custom-instructions.md").read_text()
    assert len(text) < 8000


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_web_builder_matches_python(tmp_path):
    html = (ROOT / "dist" / "web" / "index.html").read_text()
    script = re.search(r"<script>(.*)</script>", html, re.S).group(1)
    cases = [
        ("rewrite", "generic", "generic", "", "", True),
        ("draft", "generic", "energy", "passive", "british", True),
        ("rewrite", "generic", "cs-ai", "", "", False),
    ]
    from conf2journal.profiles import profiles
    for jid in profiles("journal"):
        cases.append(("rewrite", jid, "chemistry", "", "", True))
    js = script + "\nconsole.log(JSON.stringify(" + json.dumps(cases) + ".map(c => buildPrompt(...c))));"
    script_file = tmp_path / "builder.js"
    script_file.write_text(js)
    out = subprocess.run(["node", str(script_file)], capture_output=True, text=True, check=True).stdout
    got = json.loads(out)
    for (mode, j, f, v, s, lex), text in zip(cases, got):
        assert text == build_prompt(mode, j, f, v or None, s or None, include_lexicon=lex), (mode, j, f)
