from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SafetyScanAnswer(StrEnum):
    """An answer the person can give to a safety scan question.

    Attributes:
        OTHER: A free answer, typed by the person.
        SKIP: Leave the skill or hook out.
        WRITE: Write the skill or hook as it is.
    """

    OTHER = "other"
    SKIP = "skip"
    WRITE = "write"


@unique
class SafetyScanKind(StrEnum):
    """What a safety scan finding looks like.

    Attributes:
        COMMAND: A command that is dangerous to run.
        NETWORK: A call to the network, such as a download piped into a shell.
        SECRET: A literal that looks like a credential.
    """

    COMMAND = "command"
    NETWORK = "network"
    SECRET = "secret"
