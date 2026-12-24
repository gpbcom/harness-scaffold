from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import List, Set, Tuple, Type

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind


class TestInferenceNeutrality:
    INFERENCE: Path = Path(__file__).resolve().parents[4] / "src" / "hscaffold" / "module" / "adoption" / "inference"

    def sources(self) -> List[Path]:
        return sorted(self.INFERENCE.rglob("*.py"))

    def tool_names(self) -> Set[str]:
        registry = Registry()
        ids = registry.names(RegistryKind.AI_TOOL)
        adapters: List[Type[AiToolAdapter]] = [registry.get(RegistryKind.AI_TOOL, name) for name in ids]
        return set(ids) | {adapter.DISPLAY_NAME for adapter in adapters}

    def test_the_inference_has_files_to_read(self) -> None:
        names = [path.relative_to(self.INFERENCE).as_posix() for path in self.sources()]

        assert "step/step.py" in names

    def test_the_tool_names_are_read_from_the_registry(self) -> None:
        assert {"claude-code", "Claude Code"} <= self.tool_names()

    def test_no_file_names_an_ai_coding_tool(self) -> None:
        patterns = [(name, re.compile(rf"(?<!\w){re.escape(name)}(?!\w)")) for name in sorted(self.tool_names())]
        found: List[Tuple[str, str]] = []
        for path in self.sources():
            text = path.read_text(encoding="utf-8")
            found.extend(
                (path.relative_to(self.INFERENCE).as_posix(), name)
                for name, pattern in patterns
                if pattern.search(text)
            )

        assert found == []
