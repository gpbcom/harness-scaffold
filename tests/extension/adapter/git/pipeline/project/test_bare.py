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
    ("github", "python"): "f0d5024bc693bf8af1fac7ab767be9f81c1c428b051d28464aa1d8eb48bf5c79",
    ("github", "both"): "4946b0a47676916ad90477475d70a54a10bb7dc1be193b1acb0031bca983c7fb",
    ("gitlab", "python"): "59bd15c0ea89fbe061aa6949273ef42c2d76c905678c30ffc5ccc3a058215f17",
    ("gitlab", "both"): "b9c93962a130ad01efe828829671fa123775f82c0c506367383a3739127a1d40",
    ("bitbucket", "python"): "26a1cf139059fe468c44265753310e85d3aa46d4d8dc7ae4919c9779caae0b3e",
    ("bitbucket", "both"): "39047abdea4c8127dfb275714b9293a391d475da3063b0cafb963563b711d135",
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
