from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender

HOSTS = ["github", "gitlab", "bitbucket"]
LANGUAGES = [
    pytest.param("python", ["python"], id="python"),
    pytest.param("typescript", ["typescript"], id="typescript"),
    pytest.param("both", ["python", "typescript"], id="both"),
]


def config_of(host: str, languages: List[str], shards: Optional[int] = None) -> HarnessConfig:
    git: Dict[str, JsonValue] = {"host": host}
    if shards is not None:
        git["test-shards"] = shards
    entries: List[JsonValue] = list(languages)
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": entries,
        "git": git,
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


class TestUnchangedPipeline:
    def _fixture(self, host: str, name: str) -> bytes:
        path = Path(__file__).resolve().parent / "fixture" / f"{host}-{name}.txt"
        return path.read_bytes().replace(b"\r\n", b"\n")

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize(("name", "languages"), LANGUAGES)
    def test_a_pipeline_without_the_key_is_the_one_of_today(self, host: str, name: str, languages: List[str]) -> None:
        (file,) = PipelineRender().render(config_of(host, languages))

        assert file.text.encode("utf-8") == self._fixture(host, name)

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize(("name", "languages"), LANGUAGES)
    def test_a_pipeline_with_test_shards_at_one_is_the_one_of_today(
        self, host: str, name: str, languages: List[str]
    ) -> None:
        (file,) = PipelineRender().render(config_of(host, languages, shards=1))

        assert file.text.encode("utf-8") == self._fixture(host, name)

    def test_plain_git_renders_nothing_with_three_shards(self) -> None:
        config = config_of("plain", ["python"], shards=3)

        assert PipelineRender().render(config) == []
        assert PipelineRender().paths(config) == []
