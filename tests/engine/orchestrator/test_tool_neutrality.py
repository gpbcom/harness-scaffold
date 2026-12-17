from __future__ import annotations

# Standard library imports
import ast
from pathlib import Path
from typing import List

# Third-party imports
import pytest

ORCHESTRATOR = Path(__file__).resolve().parents[3] / "src" / "hscaffold" / "engine" / "orchestrator"
TOOL_WORDS = ["claude", "codex", "gemini", "cursor", "grok", "antigravity"]
ALLOWED_AI_MODULE = "hscaffold.extension.adapter.ai.tool"


def _sources() -> List[Path]:
    return sorted(ORCHESTRATOR.rglob("*.py"))


class TestToolNeutrality:
    def test_the_orchestrator_has_sources_to_read(self) -> None:
        assert _sources()

    @pytest.mark.parametrize("word", TOOL_WORDS)
    def test_no_orchestrator_file_names_a_tool(self, word: str) -> None:
        offenders = [str(path) for path in _sources() if word in path.read_text(encoding="utf-8").lower()]
        assert not offenders, f"{word!r} appears in {offenders}"

    def test_no_orchestrator_file_imports_an_ai_adapter_but_the_interface(self) -> None:
        offenders: List[str] = []
        for path in _sources():
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                modules: List[str] = []
                if isinstance(node, ast.ImportFrom) and node.module:
                    modules = [node.module]
                    if node.module == "hscaffold.extension.adapter.ai":
                        modules = [f"{node.module}.{alias.name}" for alias in node.names]
                elif isinstance(node, ast.Import):
                    modules = [alias.name for alias in node.names]
                for module in modules:
                    if module.startswith("hscaffold.extension.adapter.ai") and module != ALLOWED_AI_MODULE:
                        offenders.append(f"{path}: {module}")
        assert not offenders, f"Forbidden imports: {offenders}"
