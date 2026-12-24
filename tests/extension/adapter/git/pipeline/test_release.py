from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.pipeline.host_schema import HostSchema


class TestReleaseSyntax:
    def _config(self, host: str, languages: List[str]) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": list(languages),
            "git": {"host": host},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def _marker(self, host: str) -> str:
        return {"github": "workflow_dispatch", "gitlab": "$version", "bitbucket": "custom"}[host]

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    @pytest.mark.parametrize("languages", [["python"], ["typescript"], ["python", "typescript"]])
    def test_the_rendered_pipeline_with_its_release_job_has_no_schema_problem(
        self, host: str, languages: List[str]
    ) -> None:
        texts = {file.path: file.text for file in PipelineRender().render(self._config(host, languages))}
        (text,) = texts.values()
        assert self._marker(host) in text
        assert "hscaffold release" in text
        assert HostSchema(host).problems(text) == []
