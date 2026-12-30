from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CheckSection(StrEnum):
    """Section of the doctor report a check belongs to.

    Attributes:
        BOTH_SCOPES: Checks that hold for the two scopes together.
        CAPTURE: Checks of the capture drivers and of the interfaces they can capture.
        DRIFT: Checks of the managed files against their manifests.
        GIT_HOST: Checks of the Git host credential and its scopes.
        GLOBAL_SCOPE: Checks of the global scope.
        PROJECT_SCOPE: Checks of the project scope.
        TEAM: Checks of the people of the project and of the user of the machine.
    """

    BOTH_SCOPES = "both-scopes"
    CAPTURE = "capture"
    DRIFT = "drift"
    GIT_HOST = "git-host"
    GLOBAL_SCOPE = "global-scope"
    PROJECT_SCOPE = "project-scope"
    TEAM = "team"


@unique
class CheckStatus(StrEnum):
    """Status of one line of the doctor report.

    Attributes:
        FAIL: A problem, which makes the run exit with a failure.
        INFO: A fact worth showing, never a problem.
        OK: The check passed.
        WARN: A warning, which alone leaves the exit code at success.
    """

    FAIL = "fail"
    INFO = "info"
    OK = "ok"
    WARN = "warn"
