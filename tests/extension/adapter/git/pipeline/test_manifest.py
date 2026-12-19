from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.module.setup.generation.step.file.file import StepFiles


def config_of(host: str) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": host},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


class TestPipelineManifest:
    def _written(self, host: str, root: Path) -> Dict[str, str]:
        step_files = StepFiles("0.1.0")
        files = step_files.render_pipeline(config_of(host), root)
        manifest = step_files.write(root, AiToolScope.PROJECT, files)
        assert files
        return {entry.path: entry.hash for entry in manifest.files}

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_manifest_lists_the_pipeline_with_the_hash_of_its_bytes(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)

        paths: List[str] = sorted(listed)
        assert paths
        for path in paths:
            assert listed[path] == TextFile().digest((tmp_path / path).read_bytes())

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_an_unchanged_pipeline_is_not_flagged_by_the_drift_check(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)

        assert DriftCheck(tmp_path, listed).check().findings == []

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_pipeline_edited_by_hand_is_drifted(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)
        path = sorted(listed)[0]
        target = tmp_path / path
        target.write_bytes(target.read_bytes() + b"# edited by hand\n")

        findings = DriftCheck(tmp_path, listed).check().findings

        assert [(finding.path, finding.state) for finding in findings] == [(path, DriftState.DRIFTED)]
