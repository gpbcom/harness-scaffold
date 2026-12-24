from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.project.project import ProjectJobRender
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.pipeline.host_schema import HostSchema

HOSTS = [
    pytest.param("github", id="github"),
    pytest.param("gitlab", id="gitlab"),
    pytest.param("bitbucket", id="bitbucket"),
]


def config_of(host: str) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python", "typescript"],
        "git": {
            "host": host,
            "pipeline": {
                "images": [
                    {"name": "registry.example.com/demo/api", "file": "docker/api.Dockerfile", "context": "."},
                    {"name": "registry.example.com/demo/web", "file": "docker/web.Dockerfile", "context": "frontend"},
                ],
                "sign-command": "cosign sign --yes $IMAGE",
                "scan-command": "trivy image --exit-code 1 $IMAGE",
                "api-documents": [
                    {"path": "docs/openapi.json", "export-command": "python scripts/export_openapi.py"},
                ],
                "front-ends": ["frontend/web"],
                "stack-files": ["compose.e2e.yaml"],
                "playwright-command": "pnpm exec playwright test",
            },
        },
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


class TestFullPipelineSyntax:
    @pytest.mark.parametrize("host", HOSTS)
    def test_the_full_pipeline_has_no_schema_problem(self, host: str) -> None:
        texts = {file.path: file.text for file in PipelineRender().render(config_of(host))}

        assert len(texts) == 1
        for text in texts.values():
            assert HostSchema(host).problems(text) == []

    @pytest.mark.parametrize("host", HOSTS)
    @pytest.mark.parametrize(
        "job",
        [
            ProjectJobRender.IMAGE_JOB,
            ProjectJobRender.SCAN_JOB,
            ProjectJobRender.DOCUMENT_JOB,
            ProjectJobRender.PLAYWRIGHT_JOB,
        ],
    )
    def test_every_project_job_is_in_the_pipeline(self, host: str, job: str) -> None:
        (text,) = [file.text for file in PipelineRender().render(config_of(host))]

        assert job in text

    def test_plain_renders_nothing(self) -> None:
        config = config_of("plain")

        assert PipelineRender().render(config) == []
