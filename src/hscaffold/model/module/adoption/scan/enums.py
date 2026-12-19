from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class GapKind(StrEnum):
    """Why a part of the project is missing from the scan.

    Attributes:
        NOT_READ: The scan found the subject but could not read it.
        NOT_SCANNED: The scan did not look at the subject at all.
    """

    NOT_READ = "not-read"
    NOT_SCANNED = "not-scanned"


@unique
class ScanPart(StrEnum):
    """Part of the project a scan looks at.

    Attributes:
        AI_TOOL: The AI tools the project already uses.
        CI: The continuous integration files.
        CODE_OWNER: The code owners file.
        FILE: A file or a folder.
        GIT_HOST: The Git host of the remote.
        HOOK: The Git hooks.
        LANGUAGE: The languages and their package managers.
    """

    AI_TOOL = "ai-tool"
    CI = "ci"
    CODE_OWNER = "code-owner"
    FILE = "file"
    GIT_HOST = "git-host"
    HOOK = "hook"
    LANGUAGE = "language"
