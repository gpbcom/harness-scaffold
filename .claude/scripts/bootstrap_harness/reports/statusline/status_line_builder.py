from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class StatusLineBuilder:
    """The line Claude Code's status line shows: the branch, the open tickets, the board and the model.

    Attributes:
        ICONS (Dict[str, str]): The icon of each board column.
        SHOWN (Tuple[str, ...]): The columns whose count the line shows.
        BRANCH_ICONS (Dict[str, str]): The icon of each kind of branch.
        TICKET (re.Pattern[str]): A ticket ID, ``T<phase>.<number>``.
        GIT_TIMEOUT_S (int): How long one git command may take: the line must stay fast.
        logger (Logger): Logger instance.

    Notes:
        - The line is read from git and from the local board cache ``.git/erp/board.json``, and never waits for
          GitHub.
        - **Every git command has a short timeout**, since the status line runs on every prompt.
    """

    ICONS: ClassVar[Dict[str, str]] = {
        "backlog": "📥",
        "ready": "✅",
        "planned": "📝",
        "running": "🔄",
        "review": "👀",
        "done": "🏁",
    }
    SHOWN: ClassVar[Tuple[str, ...]] = ("ready", "planned", "running", "review")
    BRANCH_ICONS: ClassVar[Dict[str, str]] = {
        "feature": "🌿",
        "release": "🚀",
        "hotfix": "🚑",
        "bugfix": "🐛",
        "develop": "🧪",
        "master": "🏷️",
    }
    TICKET: ClassVar[re.Pattern[str]] = re.compile(r"^T\d+\.\d{2}$")
    GIT_TIMEOUT_S: ClassVar[int] = 2

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self, cwd: str, *args: str) -> str:
        """Run one git command in a folder and return its trimmed standard output.

        Args:
            cwd (str): The folder.
            *args (str): The arguments of git.

        Returns:
            str: What git printed, empty when it failed.
        """
        self.logger.debug("Running one git command in a folder and return its trimmed standard output.")
        result = subprocess.run(
            ["git", "-C", cwd, *args], capture_output=True, text=True, check=False, timeout=self.GIT_TIMEOUT_S
        )
        return result.stdout.strip()

    ############################
    # Publicly Exposed Methods #
    ############################

    def line(self, payload: JsonTypes.Object) -> str:
        """Return the status line of one Claude Code payload.

        Args:
            payload (JsonTypes.Object): What Claude Code sends: the ``workspace``, the ``cwd`` and the ``model``.

        Returns:
            str: The line, its parts joined by ``·``.

        Raises:
            OSError: When the board cache cannot be read.
            ValueError: When the board cache is not JSON.
            subprocess.SubprocessError: When a git command times out.
        """
        workspace = payload.get("workspace")
        cwd = str(workspace.get("current_dir")) if isinstance(workspace, dict) else str(payload.get("cwd") or ".")
        branch = self._git(cwd, "branch", "--show-current") or "detached"
        parts: List[str] = [f"{self.BRANCH_ICONS.get(branch.split('/')[0], '🔀')} {branch}"]
        common = self._git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
        cache_path = Path(common) / "erp" / "board.json" if common else None
        status: Dict[str, str] = {}
        if cache_path and cache_path.is_file():
            status = json.loads(cache_path.read_text(encoding="utf-8")).get("status", {})
        current = branch.split("/", 1)[1] if branch.startswith("feature/") else ""
        if self.TICKET.match(current):
            parts.append(f"🎫 {current} {self.ICONS.get(status.get(current, 'running'), '🔄')}")
        worktrees = self._git(cwd, "worktree", "list", "--porcelain")
        legacy = re.findall(r"branch refs/heads/feature/(T\d+\.\d{2})", worktrees)
        states = Path(common) / "erp" if common else None
        shared = (
            sorted(p.name for p in states.iterdir() if self.TICKET.match(p.name)) if states and states.is_dir() else []
        )
        open_tickets = sorted(set(shared) | set(legacy))
        if open_tickets:
            labels = [f"{self.ICONS.get(status.get(t, 'running'), '🔄')}{t}" for t in open_tickets]
            parts.append("open " + " ".join(labels))
        tickets = {k: v for k, v in status.items() if self.TICKET.match(k)}
        if tickets:
            counts = " ".join(f"{self.ICONS[s]}{sum(1 for v in tickets.values() if v == s)}" for s in self.SHOWN)
            done = sum(1 for v in tickets.values() if v == "done")
            parts.append(f"🗂️ {counts} 🏁{done}/{len(tickets)}")
        model = payload.get("model")
        if isinstance(model, dict) and model.get("display_name"):
            parts.append(f"🧠 {model['display_name']}")
        self.logger.debug("Built a status line of %d parts for %s.", len(parts), cwd)
        return " · ".join(parts)
