from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.module.setup.generation.step.file.file import StepFiles
from tests.extension.adapter.git.rebase.helpers import config_of, jobs_of

HOSTS = pytest.mark.parametrize("host", ["github", "gitlab"], ids=["github", "gitlab"])


class TestRebaseManifest:
    PATHS = {"github": ".github/workflows/ci.yml", "gitlab": ".gitlab-ci.yml"}

    def _written(self, host: str, root: Path) -> Dict[str, str]:
        step_files = StepFiles("0.1.0")
        files = step_files.render_pipeline(config_of(host, rebase=True), root)
        manifest = step_files.write(root, AiToolScope.PROJECT, files)
        assert "rebase" in jobs_of(host, (root / self.PATHS[host]).read_text(encoding="utf-8"))
        return {entry.path: entry.hash for entry in manifest.files}

    @HOSTS
    def test_the_manifest_lists_the_pipeline_with_the_hash_of_its_bytes(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)

        path = self.PATHS[host]
        assert listed[path] == TextFile().digest((tmp_path / path).read_bytes())

    @HOSTS
    def test_an_unchanged_pipeline_is_not_flagged_by_the_drift_check(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)

        assert DriftCheck(tmp_path, listed).check().findings == []

    @HOSTS
    def test_a_rebase_job_edited_by_hand_is_drifted(self, host: str, tmp_path: Path) -> None:
        listed = self._written(host, tmp_path)
        path = self.PATHS[host]
        target = tmp_path / path
        lines = target.read_text(encoding="utf-8").split("\n")
        header = next(position for position, line in enumerate(lines) if line.strip() == "rebase:")
        lines[header + 1] += " # edited by hand"
        target.write_text("\n".join(lines), encoding="utf-8")

        findings = DriftCheck(tmp_path, listed).check().findings

        assert [(finding.path, finding.state) for finding in findings] == [(path, DriftState.DRIFTED)]
