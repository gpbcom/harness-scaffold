from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.engine.orchestrator.pack.choice.choice import WorkflowPackChoice
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackMissing
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig


class TestWorkflowPackChoice:
    @pytest.fixture
    def choice(self, tmp_path: Path) -> WorkflowPackChoice:
        for name in ("default", "quick"):
            pack = {
                "name": name,
                "version": "1",
                "engine": ">=0.1",
                "steps": [
                    {"name": "checks", "kind": "run-gate"},
                    {"name": "code-review", "kind": "stop-for-person"},
                    {"name": "finish", "kind": "commit-and-publish"},
                ],
            }
            (tmp_path / f"{name}.yaml").write_text(yaml.safe_dump(pack), encoding="utf-8")
        return WorkflowPackChoice(WorkflowPackFile(tmp_path, "0.1.0"))

    @pytest.mark.parametrize("config", [None, OrchestratorConfig()])
    def test_a_project_that_says_nothing_is_named_default(
        self, choice: WorkflowPackChoice, config: Optional[OrchestratorConfig]
    ) -> None:
        assert choice.name_for(config) == "default"

    def test_a_project_that_names_a_pack_gets_that_name(self, choice: WorkflowPackChoice) -> None:
        assert choice.name_for(OrchestratorConfig(workflow="quick")) == "quick"

    def test_a_project_without_a_config_gets_the_default_pack(self, choice: WorkflowPackChoice) -> None:
        assert choice.choose(None).name == "default"

    def test_a_project_that_names_a_pack_gets_that_pack(self, choice: WorkflowPackChoice) -> None:
        assert choice.choose(OrchestratorConfig(workflow="quick")).name == "quick"

    def test_a_project_that_names_an_absent_pack_is_refused(self, choice: WorkflowPackChoice) -> None:
        with pytest.raises(SEWorkflowPackMissing):
            choice.choose(OrchestratorConfig(workflow="absent"))

    def test_the_default_pack_is_shipped_and_found_reading_the_shipped_app_yaml(self) -> None:
        assert WorkflowPackChoice().choose(None).name == "default"
