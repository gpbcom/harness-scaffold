from __future__ import annotations

# Standard library imports
import hashlib
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender

DIGESTS: Dict[Tuple[str, str], str] = {
    ("github", "python"): "10919ad87c54a16a59fad046ced1a8fdf5ea91f3119cf7abd50f0219bada930b",
    ("github", "both"): "da511c1337dd06179f863224670ee4b1387be49cb0404c9958bc8b4e5c92f853",
    ("gitlab", "python"): "55f54a3155de0db1f5af8958f7885bb54e834d33e7c7c24532914d5ca299ea37",
    ("gitlab", "both"): "34c66d18340dbe773fe91d409ad675508c8aaba7e7c6011fe41aadb878d75275",
    ("bitbucket", "python"): "71b464e043f929ffeb445be2dafb91d91ef612643d8ba6a3e4f373206b16a161",
    ("bitbucket", "both"): "d22cc1409aaa64476c6450c86a86335d33efe730baae8a3a6e3862fec1772674",
}
PATHS: Dict[str, List[str]] = {
    "github": [".github/workflows/ci.yml"],
    "gitlab": [".gitlab-ci.yml"],
    "bitbucket": ["bitbucket-pipelines.yml"],
}
LANGUAGE_SETS: Dict[str, List[str]] = {"python": ["python"], "both": ["python", "typescript"]}
CASES = [pytest.param(host, language, id=f"{host}-{language}") for host in PATHS for language in LANGUAGE_SETS]


def config_of(host: str, languages: List[str], pipeline: Optional[Dict[str, JsonValue]]) -> HarnessConfig:
    git: Dict[str, JsonValue] = {"host": host}
    if pipeline is not None:
        git["pipeline"] = pipeline
    entries: List[JsonValue] = list(languages)
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": entries,
        "git": git,
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def digest_of(config: HarnessConfig) -> str:
    texts = {file.path: file.text for file in PipelineRender().render(config)}
    assert len(texts) == 1
    (text,) = texts.values()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class TestBareProject:
    @pytest.mark.parametrize(("host", "language"), CASES)
    def test_a_project_without_a_pipeline_section_renders_todays_file(self, host: str, language: str) -> None:
        config = config_of(host, LANGUAGE_SETS[language], None)

        assert digest_of(config) == DIGESTS[(host, language)]

    @pytest.mark.parametrize(("host", "language"), CASES)
    def test_an_empty_pipeline_section_renders_todays_file(self, host: str, language: str) -> None:
        config = config_of(host, LANGUAGE_SETS[language], {})

        assert digest_of(config) == DIGESTS[(host, language)]

    @pytest.mark.parametrize(("host", "language"), CASES)
    def test_stack_files_alone_render_todays_file(self, host: str, language: str) -> None:
        config = config_of(host, LANGUAGE_SETS[language], {"stack-files": ["compose.e2e.yaml"]})

        assert digest_of(config) == DIGESTS[(host, language)]

    @pytest.mark.parametrize(("host", "language"), CASES)
    def test_the_paths_are_unchanged(self, host: str, language: str) -> None:
        stack_files: List[JsonValue] = ["compose.e2e.yaml"]
        pipelines: List[Optional[Dict[str, JsonValue]]] = [None, {}, {"stack-files": stack_files}]
        for pipeline in pipelines:
            config = config_of(host, LANGUAGE_SETS[language], pipeline)

            assert PipelineRender().paths(config) == PATHS[host]

    @pytest.mark.parametrize("pipeline", [{}, {"stack-files": ["compose.e2e.yaml"]}])
    def test_plain_git_still_renders_nothing_with_a_pipeline_set(self, pipeline: Dict[str, JsonValue]) -> None:
        config = config_of("plain", ["python"], pipeline)

        assert PipelineRender().render(config) == []
