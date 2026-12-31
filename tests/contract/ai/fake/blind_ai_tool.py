from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from tests.contract.ai.fake.tool import FakeAiToolAdapter


class BlindAiToolAdapter(FakeAiToolAdapter):
    """A broken adapter that neither tells a rate-limit answer nor lists the lack: the contract must refuse it.

    Attributes:
        ID (str): ``blind-fake``.
        LACKS (Tuple[Tuple[AdapterCapability, str, str], ...]): The fake's lacks but rate-limit-answer.
    """

    ID: ClassVar[str] = "blind-fake"
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = tuple(
        row for row in FakeAiToolAdapter.LACKS if row[0] != "rate-limit-answer"
    )
