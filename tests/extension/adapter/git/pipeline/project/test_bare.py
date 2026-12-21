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
    ("github", "python"): "dc91fb1866d017d6aa5e77851d2d9625d56e8947716d1bc771614a2ae4d07862",
    ("github", "both"): "b1bd5ad110e7cbf59dabbba1ef70e47c5d6ac3404d5537e1d81085f0678887bd",
    ("gitlab", "python"): "660ffa87df4380ef1da585d151ab2982a736d31aea778a1b758e7a5ed16c0591",
    ("gitlab", "both"): "49356d3cf4c298d3192bd962cee675bc33de6e9d7fb2ce0585fe451b7f4561e7",
    ("bitbucket", "python"): "02ea225ad42e891969dd31ef133902094e2dd8eddb76e47caf46bd68d07dba26",
    ("bitbucket", "both"): "82e0471c1daab1609485182dc87d7444a197259a51ec16d2aaaf416294b2f99d",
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
    texts, _ = PipelineRender().render(config)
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

        assert PipelineRender().render(config) == ({}, {})
