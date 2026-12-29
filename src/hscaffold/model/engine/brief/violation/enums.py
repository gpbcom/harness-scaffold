from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class BriefViolationKind(StrEnum):
    """Fault of a brief template, found by the template check.

    Attributes:
        MISSING_FIELD: An untrusted field of the catalogue is not in the template.
        NO_INSTRUCTION: The template does not say that the block of an untrusted field is data.
        NO_TEMPLATE: A template of the catalogue does not exist.
        OUTSIDE_BLOCK: An untrusted field stands outside a data block.
        UNCLOSED_BLOCK: The data block of an untrusted field is not closed.
    """

    MISSING_FIELD = "missing-field"
    NO_INSTRUCTION = "no-instruction"
    NO_TEMPLATE = "no-template"
    OUTSIDE_BLOCK = "outside-block"
    UNCLOSED_BLOCK = "unclosed-block"
