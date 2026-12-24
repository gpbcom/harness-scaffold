from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PackRefusalReason(StrEnum):
    """Why an offered pack update is refused.

    Attributes:
        ENGINE_RANGE: The pack needs a version of the engine outside the one installed.
        NOT_NEUTRAL: The pack is not neutral.
        SIGNATURE: The pack's signature does not fit the one expected.
        UNSIGNED: The pack carries no signature.
    """

    ENGINE_RANGE = "engine-range"
    NOT_NEUTRAL = "not-neutral"
    SIGNATURE = "signature"
    UNSIGNED = "unsigned"
