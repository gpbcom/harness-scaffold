from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# First-party imports
from hscaffold.models.ai_adapters.lacks.lack import Lack
from tests.contracts.ai_adapters.fakes.fake_ai_tool_adapter import FakeAiToolAdapter


class SilentAiToolAdapter(FakeAiToolAdapter):
    """A broken adapter that neither implements hooks nor reports the lack: the contract must refuse it.

    Attributes:
        ID (str): ``silent-fake``.
    """

    ID: ClassVar[str] = "silent-fake"

    def lacks(self) -> List[Lack]:
        return []
