from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class RuleSourceKind(StrEnum):
    """Kind of place an extracted rule comes from.

    Attributes:
        AI_INSTRUCTION: The instructions file of an AI coding tool.
        BRANCH_PROTECTION: A branch protection setting of the Git host.
        CI: A CI pipeline file.
        CODEOWNERS: A CODEOWNERS file.
        HOOK: A Git hook.
        INFERRED: Evidence an agent inferred from the code.
        LINTER_CONFIG: The configuration of a linter or a formatter.
    """

    AI_INSTRUCTION = "ai-instruction"
    BRANCH_PROTECTION = "branch-protection"
    CI = "ci"
    CODEOWNERS = "codeowners"
    HOOK = "hook"
    INFERRED = "inferred"
    LINTER_CONFIG = "linter-config"
