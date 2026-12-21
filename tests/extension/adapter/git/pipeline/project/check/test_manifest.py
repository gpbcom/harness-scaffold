from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from hscaffold.module.setup.generation.step.file.file import StepFiles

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


class TestFullPipelineManifest:
    def _written(self, host: str, root: Path) -> Dict[str, str]:
        step_files = StepFiles("0.1.0")
        files = step_files.render_pipeline(config_of(host), root)
        manifest = step_files.write(root, AiToolScope.PROJECT, files)
        assert files
        return {entry.path: entry.hash for entry in manifest.files}

    @pytest.mark.parametrize("host", HOSTS)
    def test_the_manifest_lists_the_pipeline_with_the_hash_of_its_bytes(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)

        assert sorted(listed) == sorted(PipelineRender().paths(config_of(host)))
        for path, digest in listed.items():
            assert digest == TextFile().digest((tmp_path / path).read_bytes())

    @pytest.mark.parametrize("host", HOSTS)
    def test_an_unchanged_pipeline_is_not_flagged_by_the_drift_check(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)

        assert DriftCheck(tmp_path, listed).check().findings == []

    @pytest.mark.parametrize("host", HOSTS)
    def test_a_pipeline_edited_by_hand_is_drifted(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)
        path = sorted(listed)[0]
        target = tmp_path / path
        target.write_bytes(target.read_bytes() + b"# edited by hand\n")

        findings = DriftCheck(tmp_path, listed).check().findings

        assert [(finding.path, finding.state) for finding in findings] == [(path, DriftState.DRIFTED)]

    @pytest.mark.parametrize("host", HOSTS)
    def test_an_override_is_merged_and_recorded_on_the_managed_file(self, host: str, tmp_path: Path) -> None:
        (path,) = PipelineRender().paths(config_of(host))
        folder = OverrideFolder(tmp_path)
        override = tmp_path / OverrideFolder.DEFAULT_FOLDER / path
        override.parent.mkdir(parents=True)
        override.write_text(f"{folder.header(path)}\nx-team-note: kept\n", encoding="utf-8")

        files = StepFiles("0.1.0").render_pipeline(config_of(host), tmp_path)

        ((managed, content),) = files
        assert managed.override == f"{OverrideFolder.DEFAULT_FOLDER}/{path}"
        merged = yaml.safe_load(content.decode("utf-8"))
        assert isinstance(merged, dict)
        assert merged["x-team-note"] == "kept"
