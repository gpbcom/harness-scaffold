from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from tests.extension.adapter.ai.stub_ai_tool import StubAiToolAdapter


class NoHeadlessAiToolAdapter(StubAiToolAdapter):
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability) - {AdapterCapability.HEADLESS}
