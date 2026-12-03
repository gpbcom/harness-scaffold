from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class VerificationRole(StrEnum):
    """The role that acts on a verification or a repair, as the audit events of the team record it.

    Attributes:
        RELEASE_ENGINEER (str): Opens, supersedes and starts.
        TEST_ENGINEER (str): Runs the checks and guards the checkout.
        CODE_REVIEWER (str): Gives the verdict.
        MAINTAINER (str): Decides what the roles cannot, after an escalation.
    """

    RELEASE_ENGINEER = "release engineer"
    TEST_ENGINEER = "test engineer"
    CODE_REVIEWER = "code reviewer"
    MAINTAINER = "maintainer"
