from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List

import pytest

from hscaffold.engine.orchestrator.pack.check.check import WorkflowPackCheck
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckNotNeutral
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile


class TestShippedPackCheck:
    LINES: ClassVar[List[str]] = [
        "name: sample",
        'version: "1"',
        'engine: ">=0.1"',
        "steps:",
        "  - {name: plan, kind: run-agent, agent-kind: planner, tier: strong}",
        "  - {name: plan-approval, kind: stop-for-person}",
        "  - {name: start-gate, kind: run-gate}",
        "  - {name: implement, kind: run-agent, agent-kind: implementer}",
        "  - {name: done-check, kind: run-gate}",
        "  - {name: code-review, kind: stop-for-person}",
        "  - {name: finish, kind: commit-and-publish}",
    ]
    WORD_LINE: ClassVar[int] = 8

    def _check_of(self, folder: Path, lines: List[str]) -> WorkflowPackCheck:
        (folder / "sample.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return WorkflowPackCheck(WorkflowPackFile(folder, version="0.1.0"))

    def test_the_shipped_packs_pass_the_check(self) -> None:
        assert WorkflowPackCheck().check_all() == ["default", "quick", "thorough"]

    def test_a_neutral_pack_of_a_folder_passes_the_check(self, tmp_path: Path) -> None:
        assert self._check_of(tmp_path, self.LINES).check("sample").name == "sample"

    @pytest.mark.parametrize("word", ["opus", "openai", "codex"])
    def test_a_pack_naming_a_model_a_provider_or_a_tool_is_refused_with_its_line(
        self, tmp_path: Path, word: str
    ) -> None:
        lines = list(self.LINES)
        lines[self.WORD_LINE - 1] = lines[self.WORD_LINE - 1].replace("name: implement,", f"name: ask-{word},")

        with pytest.raises(SEWorkflowPackCheckNotNeutral) as raised:
            self._check_of(tmp_path, lines).check("sample")

        assert raised.value.cause == f"Workflow pack sample names {word} on line {self.WORD_LINE}."
        assert raised.value.action == WorkflowPackCheck.NOT_NEUTRAL_ACTION
