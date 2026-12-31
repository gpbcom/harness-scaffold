from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PackKind(StrEnum):
    """Kind of content a pack installed from a Git repository holds.

    Attributes:
        AGENT: A pack of agent definitions.
        CATALOGUE: A pack of catalogues.
        COMPANY: A company configuration that harness.yaml extends.
        LANGUAGE: A pack of language data.
        RULE: A pack of rules.
        WORKFLOW: A pack of workflows.
    """

    AGENT = "agent"
    CATALOGUE = "catalogue"
    COMPANY = "company"
    LANGUAGE = "language"
    RULE = "rule"
    WORKFLOW = "workflow"
