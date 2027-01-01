from __future__ import annotations

# Standard library imports
import json

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter


class TestClaudeCodeSettingsSandbox:
    @pytest.mark.parametrize("template_id", ["claude-code/settings", "claude-code/ci-settings"])
    def test_the_shipped_settings_never_turn_the_sandbox_on_for_a_person(self, template_id: str) -> None:
        paths = {template.id: template.path for template in ClaudeCodeAdapter().templates()}

        settings = json.loads(paths[template_id].read_text(encoding="utf-8"))

        assert "sandbox" not in settings
