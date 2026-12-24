from __future__ import annotations

# Standard library imports
import json
import shlex
from typing import Dict, List, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.pipeline.host_schema import HostSchema

Language = Union[str, Dict[str, str]]

HOSTS = ["github", "gitlab", "bitbucket"]
LANGUAGES = [
    pytest.param(["python"], id="python"),
    pytest.param([{"id": "python", "toolchain": "poetry"}], id="python-poetry"),
    pytest.param(["typescript"], id="typescript"),
    pytest.param(["python", "typescript"], id="both"),
]
BROKEN = {
    "github": "on: push\njobs: 5\n",
    "gitlab": "stages: build\n",
    "bitbucket": "pipelines: 5\n",
}


def config_of(host: str, languages: List[Language]) -> HarnessConfig:
    entries: List[JsonValue] = []
    for language in languages:
        entries.append(dict(language) if isinstance(language, dict) else language)
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": entries,
        "git": {"host": host},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


class TestPipelineSyntax:
    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("languages", LANGUAGES)
    def test_the_rendered_pipeline_has_no_schema_problem(self, host: str, languages: List[Language]) -> None:
        texts = {file.path: file.text for file in PipelineRender().render(config_of(host, languages))}

        assert len(texts) == 1
        for text in texts.values():
            assert HostSchema(host).problems(text) == []

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("languages", LANGUAGES)
    def test_every_ci_command_of_every_pack_is_in_the_pipeline(self, host: str, languages: List[Language]) -> None:
        config = config_of(host, languages)
        (text,) = [file.text for file in PipelineRender().render(config)]

        for pack in PackSet().packs(config):
            steps = pack.ci_steps(config)
            assert steps
            for step in steps:
                command = shlex.join(step.arguments)
                assert json.dumps(command, ensure_ascii=False)[1:-1] in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_broken_pipeline_gives_a_problem(self, host: str) -> None:
        assert HostSchema(host).problems(BROKEN[host]) != []

    def test_plain_renders_nothing(self) -> None:
        config = config_of("plain", ["python"])

        assert PipelineRender().render(config) == []
        assert PipelineRender().paths(config) == []
