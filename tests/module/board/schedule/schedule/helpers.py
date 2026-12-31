from __future__ import annotations

# Standard library imports
from io import StringIO
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.module.board.schedule.catalog.catalog import BoardScheduleCatalog

SAMPLE_REASON = "A sample cloud run starts from a fresh clone."


def a_catalog(always_allow: List[str]) -> BoardScheduleCatalog:
    return BoardScheduleCatalog.model_validate(
        {
            "task-name": "sample-task",
            "prompt": "Call the board-babysit skill of the sample.",
            "schedule": "daily at noon",
            "permissions": ["Allow the sample read.", "Allow the sample comment."],
            "always-allow": always_allow,
            "cloud-reason": SAMPLE_REASON,
        }
    )


def the_adapters() -> List[AiToolAdapter]:
    return [ClaudeCodeAdapter(), CodexAdapter(), GeminiAdapter()]


def a_console(out: StringIO) -> TerminalConsole:
    return TerminalConsole(ModeProbe(environment={}, stdout=out, plain=True))


def the_tree(folder: Path) -> List[str]:
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*"))
