from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class LanguageCommand(StrEnum):
    """The commands of a language that a ``languages`` entry may set.

    Attributes:
        INSTALL: Installs the dependencies.
        FORMAT: Formats the code.
        LINT: Lints the code.
        TYPECHECK: Checks the types.
        TEST: Runs the tests.
    """

    INSTALL = "install"
    FORMAT = "format"
    LINT = "lint"
    TYPECHECK = "typecheck"
    TEST = "test"
