from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AiToolId(StrEnum):
    """The AI tools harness.yaml can name.

    Attributes:
        CLAUDE_CODE: Claude Code.
        CODEX: Codex.
        GEMINI: Gemini.
        CURSOR: Cursor.
        ANTIGRAVITY: Antigravity CLI.
        OPENCODE: OpenCode.
        AGENTS_MD: The common layer, ``AGENTS.md`` and Agent Skills, for any tool with no adapter.
    """

    CLAUDE_CODE = "claude-code"
    CODEX = "codex"
    GEMINI = "gemini"
    CURSOR = "cursor"
    ANTIGRAVITY = "antigravity"
    OPENCODE = "opencode"
    AGENTS_MD = "agents-md"


@unique
class AiToolScope(StrEnum):
    """Where the files of an AI tool are installed.

    Attributes:
        PROJECT: In the project.
        GLOBAL: In the user's home.
    """

    PROJECT = "project"
    GLOBAL = "global"
