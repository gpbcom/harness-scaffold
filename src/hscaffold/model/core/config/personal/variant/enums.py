from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class VariantPartKind(StrEnum):
    """Kind of a part of a personal variant.

    Attributes:
        OVERRIDE: A personal override of a file of the project's method.
        RULE: A personal rule.
        WORKFLOW: The workflow pack the person chose.
    """

    OVERRIDE = "override"
    RULE = "rule"
    WORKFLOW = "workflow"
