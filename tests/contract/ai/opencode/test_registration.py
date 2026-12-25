from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind


class TestOpenCodeRegistration:
    def test_the_registry_lists_opencode_among_the_ai_tools(self) -> None:
        assert "opencode" in Registry().names(RegistryKind.AI_TOOL)

    def test_the_registry_gives_the_opencode_adapter_class(self) -> None:
        assert Registry().get(RegistryKind.AI_TOOL, "opencode") is OpenCodeAdapter

    @pytest.mark.parametrize("scope", ["project", "global"])
    def test_harness_yaml_may_name_opencode_at_both_scopes(self, scope: str) -> None:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "opencode", "scope": scope}],
            }
        )

        assert config.ai_tools[0].id == AiToolId.OPENCODE
