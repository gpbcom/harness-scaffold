from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CommentStyle(StrEnum):
    """How a file type writes a comment of one line.

    Attributes:
        HASH: The comment starts with ``#``.
        MARKUP: The comment is between ``<!--`` and ``-->``.
        SLASH: The comment starts with ``//``.
    """

    HASH = "hash"
    MARKUP = "markup"
    SLASH = "slash"


@unique
class ManagedFileKind(StrEnum):
    """Kind of file the tool generates and manages.

    Attributes:
        AGENT: An agent definition.
        CI: A continuous integration file.
        COMMAND: A command of the AI tool.
        HOOK: A hook.
        INSTRUCTIONS: The instructions file of the AI tool.
        PERMISSIONS: A permissions file.
        RULE: A rule.
        SKELETON: A file of the project skeleton.
        SKILL: A skill.
    """

    AGENT = "agent"
    CI = "ci"
    COMMAND = "command"
    HOOK = "hook"
    INSTRUCTIONS = "instructions"
    PERMISSIONS = "permissions"
    RULE = "rule"
    SKELETON = "skeleton"
    SKILL = "skill"
