from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, Tuple

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from tests.contract.ai.fake.blind_ai_tool import BlindAiToolAdapter
from tests.contract.ai.fake.tool import FakeAiToolAdapter


class ClaimAiToolAdapter(FakeAiToolAdapter):
    """A broken adapter that declares a rate-limit answer its reader cannot tell: the contract must refuse it.

    Attributes:
        ID (str): ``claim-fake``.
        CAPABILITIES (FrozenSet[AdapterCapability]): The fake's and rate-limit-answer.
        LACKS (Tuple[Tuple[AdapterCapability, str, str], ...]): The fake's lacks but rate-limit-answer.
    """

    ID: ClassVar[str] = "claim-fake"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = FakeAiToolAdapter.CAPABILITIES | frozenset(
        capability for capability in AdapterCapability if capability == "rate-limit-answer"
    )
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = BlindAiToolAdapter.LACKS
