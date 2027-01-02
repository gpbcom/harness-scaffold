from __future__ import annotations

# Standard library imports
import logging
import shlex
from typing import Dict, List, Optional, Sequence

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestShardLack:
    def _config(self, host: str, shards: Optional[int], languages: Sequence[str] = ("typescript",)) -> HarnessConfig:
        git: Dict[str, JsonValue] = {"host": host}
        if shards is not None:
            git["test-shards"] = shards
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": list(languages),
                "git": git,
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _text(self, render: PipelineRender, config: HarnessConfig) -> str:
        (file,) = render.render(config)
        return file.text

    def _host_name(self, config: HarnessConfig) -> str:
        adapter = AdapterLookup().git_host(config)
        return adapter.DISPLAY_NAME or adapter.ID

    def _values(self, node: JsonValue) -> List[str]:
        if isinstance(node, str):
            return [node]
        if isinstance(node, dict):
            return [text for value in node.values() for text in self._values(value)]
        if isinstance(node, list):
            return [text for item in node for text in self._values(item)]
        return []

    def _custom(self, name: str) -> PipelineRender:
        step = CiStep(name=name, arguments=["make", "check"], tool_versions=[], working_folder=".")
        return PipelineRender(AdapterLookup(), StandInPackSet([StepPack("alpha", [step])]))

    def _warnings(self, caplog: pytest.LogCaptureFixture) -> List[logging.LogRecord]:
        return [
            record
            for record in caplog.records
            if record.levelno == logging.WARNING and record.name.startswith("hscaffold.")
        ]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_typescript_job_is_rendered_as_with_no_key(self, host: str) -> None:
        config = self._config(host, 3)
        text = self._text(PipelineRender(), config)
        assert text == self._text(PipelineRender(), self._config(host, None))
        (step,) = [step for step in TypeScriptPack().ci_steps(config) if step.name == "test"]
        command = shlex.join(step.arguments)
        assert any(command in value for value in self._values(yaml.safe_load(text)))

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_pack_that_cannot_split_is_reported_with_the_pack_and_the_host(self, host: str) -> None:
        config = self._config(host, 3)
        (lack,) = PipelineRender().shard_lacks(config)
        pack = TypeScriptPack().describe().name
        assert lack.operation == "test-shards"
        assert lack.reason == f"The language pack {pack} cannot split its tests on {self._host_name(config)}."
        assert lack.instead == "Its test step runs in one job."
        assert lack.off is False

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_reporting_a_lack_logs_a_warning(self, host: str, caplog: pytest.LogCaptureFixture) -> None:
        config = self._config(host, 3)
        with caplog.at_level(logging.WARNING):
            PipelineRender().shard_lacks(config)
        assert self._warnings(caplog)

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_rendering_a_pack_that_cannot_split_logs_a_warning(
        self, host: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = self._config(host, 3)
        with caplog.at_level(logging.WARNING):
            PipelineRender().render(config)
        assert self._warnings(caplog)

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_with_python_too_only_typescript_is_lacking(self, host: str) -> None:
        (lack,) = PipelineRender().shard_lacks(self._config(host, 3, ("python", "typescript")))
        assert TypeScriptPack().describe().name in lack.reason
        assert "Python" not in lack.reason

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_custom_test_command_cannot_split_and_keeps_its_one_job(self, host: str) -> None:
        config = self._config(host, 3)
        assert self._text(self._custom("test"), config) == self._text(self._custom("test"), self._config(host, None))
        (lack,) = self._custom("test").shard_lacks(config)
        assert lack.reason == f"The language pack Alpha cannot split its tests on {self._host_name(config)}."

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_pack_without_a_test_step_lacks_nothing(self, host: str) -> None:
        assert self._custom("lint").shard_lacks(self._config(host, 3)) == []

    @pytest.mark.parametrize("shards", [None, 1], ids=["no-key", "one-shard"])
    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_one_shard_lacks_nothing(self, host: str, shards: Optional[int]) -> None:
        assert PipelineRender().shard_lacks(self._config(host, shards)) == []

    def test_plain_git_lacks_nothing(self) -> None:
        assert PipelineRender().shard_lacks(self._config("plain", 3)) == []
