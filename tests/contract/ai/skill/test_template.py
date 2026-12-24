from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter


class TestTemplate:
    ADAPTERS: ClassVar[List[Type[AiToolAdapter]]] = [
        ClaudeCodeAdapter,
        CodexAdapter,
        GeminiAdapter,
        CursorAdapter,
        AntigravityAdapter,
        AgentsMdAdapter,
    ]

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_every_command_file_has_one_template_with_an_existing_file(self, adapter_type: Type[AiToolAdapter]) -> None:
        adapter = adapter_type()
        templates = adapter.templates()
        ids = [template.id for template in templates]

        for scope in adapter.scopes():
            files = adapter.command_files(scope.name)

            assert files
            for spec in files:
                assert ids.count(spec.template) == 1, spec.template
                path = templates[ids.index(spec.template)].path
                assert path.is_file(), path

    @pytest.mark.parametrize("adapter_type", ADAPTERS)
    def test_no_template_id_of_an_adapter_comes_twice(self, adapter_type: Type[AiToolAdapter]) -> None:
        adapter = adapter_type()
        ids = [template.id for template in adapter.templates()]

        assert [template.id for template in adapter.command_templates() if template.id not in ids] == []
        assert len(ids) == len(set(ids))
