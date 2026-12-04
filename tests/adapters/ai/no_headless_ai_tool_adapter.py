from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet

# First-party imports
from hscaffold.models.ai_adapters.enums import AdapterCapability
from tests.adapters.ai.stub_ai_tool_adapter import StubAiToolAdapter


class NoHeadlessAiToolAdapter(StubAiToolAdapter):
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability) - {AdapterCapability.HEADLESS}
