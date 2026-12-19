from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class SummaryChoice(StrEnum):
    """The answer to the confirmation question of the summary.

    Attributes:
        EDIT (str): Go back and change an answer.
        NO (str): Stop without writing anything.
        YES (str): Write the files.
    """

    EDIT = "edit"
    NO = "no"
    YES = "yes"


@unique
class SummaryGroupKind(StrEnum):
    """The kind of source a group of files comes from.

    Attributes:
        AI_TOOL (str): An AI tool adapter.
        CI (str): The CI pipeline of the Git host.
        HARNESS (str): The harness itself.
        MODULE (str): A module pack.
        SKELETON (str): A language skeleton.
    """

    AI_TOOL = "ai-tool"
    CI = "ci"
    HARNESS = "harness"
    MODULE = "module"
    SKELETON = "skeleton"


@unique
class SummaryStep(StrEnum):
    """The wizard step that chose a source.

    Attributes:
        AI_TOOLS (str): The AI tools step.
        GIT (str): The git step.
        LANGUAGES (str): The languages step.
        MODULES (str): The modules step.
        PROJECT (str): The project step.
        PROJECT_MANAGEMENT (str): The project management step.
    """

    AI_TOOLS = "ai-tools"
    GIT = "git"
    LANGUAGES = "languages"
    MODULES = "modules"
    PROJECT = "project"
    PROJECT_MANAGEMENT = "project-management"
