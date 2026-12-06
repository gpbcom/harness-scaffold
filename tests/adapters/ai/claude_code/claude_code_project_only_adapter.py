from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.adapters.ai.claude_code.claude_code_adapter import ClaudeCodeAdapter
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec


class ClaudeCodeProjectOnlyAdapter(ClaudeCodeAdapter):
    def scopes(self) -> List[ScopeSpec]:
        return super().scopes()[:1]
