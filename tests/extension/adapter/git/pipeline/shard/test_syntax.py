from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.pipeline.host_schema import HostSchema

Language = Union[str, Dict[str, str]]

HOSTS = ["github", "gitlab", "bitbucket"]
SHARDS = [2, 4]
LANGUAGES = [
    pytest.param(["python"], id="python"),
    pytest.param([{"id": "python", "toolchain": "poetry"}], id="python-poetry"),
    pytest.param(["typescript"], id="typescript"),
    pytest.param(["python", "typescript"], id="both"),
]


def config_of(host: str, languages: List[Language], shards: Optional[int] = None) -> HarnessConfig:
    git: Dict[str, JsonValue] = {"host": host}
    if shards is not None:
        git["test-shards"] = shards
    entries: List[JsonValue] = []
    for language in languages:
        entries.append(dict(language) if isinstance(language, dict) else language)
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": entries,
        "git": git,
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


class TestShardedSyntax:
    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("shards", SHARDS)
    @pytest.mark.parametrize("languages", LANGUAGES)
    def test_the_sharded_pipeline_has_no_schema_problem(
        self, host: str, shards: int, languages: List[Language]
    ) -> None:
        (file,) = PipelineRender().render(config_of(host, languages, shards))

        assert HostSchema(host).problems(file.text) == []

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("shards", SHARDS)
    @pytest.mark.parametrize("languages", LANGUAGES)
    def test_the_sharded_pipeline_stays_the_one_managed_file(
        self, host: str, shards: int, languages: List[Language]
    ) -> None:
        plain = config_of(host, languages)
        sharded = config_of(host, languages, shards)

        (before,) = PipelineRender().render(plain)
        (after,) = PipelineRender().render(sharded)

        assert PipelineRender().paths(sharded) == PipelineRender().paths(plain)
        assert (after.path, after.tool, after.template, after.kind) == (
            before.path,
            before.tool,
            before.template,
            before.kind,
        )
