from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# First-party imports
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from tests.contract.ai.fake.tool import FakeAiToolAdapter


class SilentAiToolAdapter(FakeAiToolAdapter):
    """A broken adapter that neither implements hooks nor reports the lack: the contract must refuse it.

    Attributes:
        ID (str): ``silent-fake``.
    """

    ID: ClassVar[str] = "silent-fake"

    def lacks(self) -> List[Lack]:
        return []
