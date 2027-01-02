from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender


class TestShardGate:
    SHARD_IDS = ["python-shard-1", "python-shard-2", "python-shard-3"]
    CHECK_ID = "python-shards"
    TODAY = (
        "!cancelled() && !failure() && github.event_name == 'pull_request' "
        "&& github.event.pull_request.head.repo.full_name == github.repository "
        "&& !github.event.pull_request.draft"
    )

    def _document(self, host: str, shards: Optional[int] = 3) -> JsonValue:
        git: Dict[str, JsonValue] = {"host": host}
        if shards is not None:
            git["test-shards"] = shards
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": git,
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        (file,) = PipelineRender().render(config)
        return yaml.safe_load(file.text)

    def _at(self, node: JsonValue, *keys: str) -> JsonValue:
        for key in keys:
            assert isinstance(node, dict)
            node = node[key]
        return node

    def _items(self, node: JsonValue) -> List[JsonValue]:
        assert isinstance(node, list)
        return node

    def _names(self, node: JsonValue) -> List[str]:
        if isinstance(node, dict):
            own = [str(node["name"])] if "name" in node else []
            return own + [name for value in node.values() for name in self._names(value)]
        if isinstance(node, list):
            return [name for item in node for name in self._names(item)]
        return []

    def test_the_github_automerge_job_needs_every_shard_and_the_check(self) -> None:
        needs = self._items(self._at(self._document("github"), "jobs", "automerge", "needs"))
        assert {*self.SHARD_IDS, self.CHECK_ID} <= {str(need) for need in needs}

    def test_the_github_automerge_job_runs_only_after_a_successful_check(self) -> None:
        condition = self._at(self._document("github"), "jobs", "automerge", "if")
        assert "needs.python-shards.result == 'success'" in str(condition)

    def test_a_failed_or_skipped_shard_makes_the_github_check_run_and_fail(self) -> None:
        condition = self._at(self._document("github"), "jobs", self.CHECK_ID, "if")
        assert "!cancelled()" in str(condition)

    def test_the_gitlab_automerge_job_needs_every_shard_and_the_check(self) -> None:
        needs = self._items(self._at(self._document("gitlab"), "automerge", "needs"))
        assert {*self.SHARD_IDS, self.CHECK_ID} <= {str(need) for need in needs}

    def test_the_bitbucket_automerge_step_comes_after_the_shards_and_the_check(self) -> None:
        steps = self._items(self._at(self._document("bitbucket"), "pipelines", "pull-requests", "**"))
        (parallel,) = [position for position, item in enumerate(steps) if isinstance(item, dict) and "parallel" in item]
        names = self._names(steps[parallel])
        assert [f"Python (shard {index} of 3)" for index in (1, 2, 3)] == names
        (check,) = [position for position, item in enumerate(steps) if "Python shards" in self._names(item)]
        (merge,) = [position for position, item in enumerate(steps) if "Automerge" in self._names(item)]
        assert parallel < check < merge

    @pytest.mark.parametrize("shards", [None, 1], ids=["no-key", "one-shard"])
    def test_without_shards_the_github_condition_is_today_s(self, shards: Optional[int]) -> None:
        assert self._at(self._document("github", shards), "jobs", "automerge", "if") == self.TODAY
