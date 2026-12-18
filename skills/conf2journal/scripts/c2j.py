#!/usr/bin/env python3
"""Run the vendored conf2journal CLI (lint, prompt, guide, list) without installing it.

Example: python scripts/c2j.py lint --journal elsevier --field chemistry draft.md
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from conf2journal.cli import main  # noqa: E402

raise SystemExit(main())
