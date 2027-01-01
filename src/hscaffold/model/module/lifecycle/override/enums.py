from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class OverrideLevel(StrEnum):
    """The level an override is proposed to.

    Attributes:
        COMPANY (str): The company configuration.
        ENGINE (str): The engine itself, proposed by an issue.
        PROJECT (str): The project.
    """

    COMPANY = "company"
    ENGINE = "engine"
    PROJECT = "project"
