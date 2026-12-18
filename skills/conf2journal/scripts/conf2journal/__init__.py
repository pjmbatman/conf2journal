"""conf2journal: journal-register writing and rewriting for LLM-assisted manuscripts."""

__version__ = "0.1.0"

from .compose import build_prompt, style_guide  # noqa: E402
from .lint import lint_text  # noqa: E402

__all__ = ["build_prompt", "style_guide", "lint_text", "__version__"]
