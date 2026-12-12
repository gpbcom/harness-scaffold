from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SetupStepKind(StrEnum):
    """The kind of work one setup step does.

    Attributes:
        CI (str): Writes the continuous integration files.
        GIT_INIT (str): Initialises the git repository.
        HARNESS (str): Writes the harness files.
        MODULE (str): Installs one module pack.
        SKELETON (str): Writes the language skeleton.
        VERIFY (str): Verifies the written project.
    """

    CI = "ci"
    GIT_INIT = "git-init"
    HARNESS = "harness"
    MODULE = "module"
    SKELETON = "skeleton"
    VERIFY = "verify"


@unique
class SetupStepState(StrEnum):
    """The state of one setup step.

    Attributes:
        DONE (str): The step ran and succeeded.
        FAILED (str): The step ran and failed.
        PENDING (str): The step has not run yet.
        RUNNING (str): The step is running.
        SKIPPED (str): The step was left out, as its work was already done.
    """

    DONE = "done"
    FAILED = "failed"
    PENDING = "pending"
    RUNNING = "running"
    SKIPPED = "skipped"
