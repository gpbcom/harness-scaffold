from __future__ import annotations

from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.project.project import ProjectJobRender
from hscaffold.module.setup.generation.pipeline.render import PipelineRender

HOSTS = [
    pytest.param("github", id="github"),
    pytest.param("gitlab", id="gitlab"),
    pytest.param("bitbucket", id="bitbucket"),
]
BILLING_EXPORT_COMMAND = "uv run python -m billing.export"
EXPORT_COMMAND = "uv run python -m api.export"


def config_of(host: str, pipeline: JsonValue) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": host, "pipeline": pipeline},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def documents() -> JsonValue:
    return {
        "api-documents": [
            {"path": "api/openapi.json", "export-command": EXPORT_COMMAND},
            {"path": "billing/openapi.json", "export-command": BILLING_EXPORT_COMMAND, "seed-variable": "HASH_SEED"},
        ]
    }


def rendered(host: str, pipeline: JsonValue) -> str:
    texts = {file.path: file.text for file in PipelineRender().render(config_of(host, pipeline))}
    assert len(texts) == 1
    return next(iter(texts.values()))


def lines_of(text: str) -> List[str]:
    return [line.strip() for line in text.splitlines()]


class TestApiDocumentExport:
    @pytest.mark.parametrize("host", HOSTS)
    def test_a_job_is_named_for_the_api_documents(self, host: str) -> None:
        text = rendered(host, documents())

        assert ProjectJobRender.DOCUMENT_JOB in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_each_document_is_exported_under_two_different_hash_seeds(self, host: str) -> None:
        text = rendered(host, documents())

        first, second = ProjectJobRender.HASH_SEEDS
        assert first != second
        for variable in ("PYTHONHASHSEED", "HASH_SEED"):
            assert f"{variable}={first}" in text
            assert f"{variable}={second}" in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_export_command_runs_twice_for_its_document(self, host: str) -> None:
        text = rendered(host, documents())

        assert text.count(EXPORT_COMMAND) == 2

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("path", ["api/openapi.json", "billing/openapi.json"])
    def test_the_first_export_is_copied_and_compared_with_cmp(self, host: str, path: str) -> None:
        text = rendered(host, documents())

        assert f"cp {path} {path}.seed-1" in text
        assert f"cmp -s {path}.seed-1 {path}" in text

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize("path", ["api/openapi.json", "billing/openapi.json"])
    def test_the_failure_names_the_document_and_the_hash_seeds(self, host: str, path: str) -> None:
        text = rendered(host, documents())

        assert f"{path} differs between two hash seeds" in text

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_default_seed_variable_is_pythonhashseed(self, host: str) -> None:
        text = rendered(host, {"api-documents": [{"path": "api/openapi.json", "export-command": EXPORT_COMMAND}]})

        first, second = ProjectJobRender.HASH_SEEDS
        assert f"PYTHONHASHSEED={first}" in text
        assert f"PYTHONHASHSEED={second}" in text

    def test_the_job_carries_the_tool_setup_of_the_python_pack_on_github(self) -> None:
        text = rendered("github", documents())

        job = text[text.index(ProjectJobRender.DOCUMENT_JOB) :]
        assert "astral-sh/setup-uv" in job

    @pytest.mark.parametrize("host", HOSTS)
    def test_no_api_documents_gives_no_such_job(self, host: str) -> None:
        text = rendered(host, {"front-ends": ["frontend"], "playwright-command": "pnpm exec playwright test"})

        assert ProjectJobRender.DOCUMENT_JOB not in text
        assert "differs between two hash seeds" not in text
