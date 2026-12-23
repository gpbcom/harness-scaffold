from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.pack.choice.choice import WorkflowPackChoice
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackMissing
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.module.ticket.review.choice.choice import ReviewLensChoice


class TestReviewLensChoice:
    @staticmethod
    def _default_pack(name: str) -> Dict[str, JsonValue]:
        data = WorkflowPackFile().read("default").model_dump(mode="json")
        data["name"] = name
        return data

    @staticmethod
    def _choice_of(folder: Path, name: str, data: Dict[str, JsonValue]) -> ReviewLensChoice:
        (folder / f"{name}.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return ReviewLensChoice(WorkflowPackChoice(WorkflowPackFile(folder=folder, version="0.1.0")))

    @pytest.mark.parametrize("orchestrator", [None, OrchestratorConfig()])
    def test_a_project_that_names_no_pack_gets_the_single_review_of_the_specifications(
        self, orchestrator: Optional[OrchestratorConfig]
    ) -> None:
        assert ReviewLensChoice().lenses(orchestrator) == [ReviewLens.SPECIFICATIONS]

    def test_a_pack_that_lists_lenses_on_its_review_step_gives_them_in_order(self, tmp_path: Path) -> None:
        data = self._default_pack("lensed")
        steps = data["steps"]
        assert isinstance(steps, list)
        review = next(step for step in steps if isinstance(step, dict) and step["name"] == "review")
        review["lenses"] = ["specifications", "tests", "security"]
        choice = self._choice_of(tmp_path, "lensed", data)

        assert choice.lenses(OrchestratorConfig(workflow="lensed")) == [
            ReviewLens.SPECIFICATIONS,
            ReviewLens.TESTS,
            ReviewLens.SECURITY,
        ]

    def test_a_pack_with_no_review_step_gets_the_single_review_of_the_specifications(self, tmp_path: Path) -> None:
        data = self._default_pack("unreviewed")
        steps = data["steps"]
        assert isinstance(steps, list)
        data["steps"] = [step for step in steps if isinstance(step, dict) and step["agent-kind"] != "reviewer"]
        choice = self._choice_of(tmp_path, "unreviewed", data)

        assert choice.lenses(OrchestratorConfig(workflow="unreviewed")) == [ReviewLens.SPECIFICATIONS]

    def test_a_pack_that_does_not_exist_is_refused(self, tmp_path: Path) -> None:
        choice = ReviewLensChoice(WorkflowPackChoice(WorkflowPackFile(folder=tmp_path, version="0.1.0")))

        with pytest.raises(SEWorkflowPackMissing):
            choice.lenses(OrchestratorConfig(workflow="absent"))
