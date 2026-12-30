from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.render import PipelineRender


class TestUnchanged:
    def _config(self, host: str, release: Optional[Dict[str, JsonValue]]) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": host},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if release is not None:
            data["release"] = release
        return HarnessConfig.model_validate(data)

    @pytest.mark.parametrize("release", [None, {}, {"artefacts": []}], ids=["no-section", "empty", "no-artefact"])
    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_pipeline_with_no_artefact_is_byte_for_byte_today_s(
        self, host: str, release: Optional[Dict[str, JsonValue]]
    ) -> None:
        today = Path(__file__).resolve().parent / "today" / f"{host}.txt"
        (file,) = PipelineRender().render(self._config(host, release))
        assert file.text.encode("utf-8") == today.read_bytes()
