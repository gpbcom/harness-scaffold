from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class ClaudeCodeProjectOnlyAdapter(ClaudeCodeAdapter):
    def scopes(self) -> List[ScopeSpec]:
        return super().scopes()[:1]
