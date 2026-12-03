from __future__ import annotations

# Standard library imports
import json
import os
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class BoardConfig:
    """Where the board of the roadmap lives on GitHub and on disk, and the vocabulary of its columns.

    Attributes:
        PLAN_PAGE (str): The page of the parallel plan, linked from every issue.
        BRANCH (str): The branch the issues link to.
        PAUSE_ENV (str): The variable that sets the pause between two writes to GitHub.
        ALREADY_LINKED (Pattern[str]): What GitHub answers when a link or an item already exists.
        STATUSES (List[Tuple[str, str, str, str]]): The key, name, colour and description of each column.
        DEFAULT_OPTIONS (Dict[str, str]): The options a new project has, and the column each becomes.
        LABELS (Dict[str, Tuple[str, str]]): The colour and description of each fixed label.
        VIEWS (List[Tuple[str, str, str]]): The name, layout and filter of each view of the project.
        ICON (Dict[str, str]): The icon of each column.
        paths (RoadmapPaths): Where the roadmap is.
        harness (Path): The root of the repository that holds the harness.
        root (Path): The root of the repository whose roadmap is read.
        roadmap (Path): The folder of the phase pages.
        roadmap_path (str): The folder of the phase pages, relative to the root.
        identity (Dict[str, str]): The content of ``.claude/harness.json``.
        main (Path): The main checkout.
        state_file (Path): The tracked record of what exists on GitHub, ``.claude/github.json``.
        cache_dir (Path): The local cache folder, ``.git/erp``.
        cache (Path): The cache the status line reads, ``board.json``.
        items (Path): The cache of the cards' columns, ``board-items.json``.
        repo (str): The ``owner/name`` of the repository.
        owner (str): The owner of the repository.
        name (str): The name of the repository.
        owner_field (str): The GraphQL field of the owner, ``organization`` or ``user``.
        product (str): The name of the product.
        tree (str): The URL of the branch's tree on GitHub.
        blob (str): The URL of the roadmap folder on GitHub.
        project_title (str): The title of the project.
        pause_s (float): The pause between two writes to GitHub, against its secondary rate limit.
        logger (Logger): Logger instance.

    Notes:
        - ``HS_REPOSITORY`` names another repository to read the roadmap and the tickets from (the tests use it).
        - ``HS_BOARD_PAUSE_S`` sets the pause between two writes to GitHub: the tests set it to 0.
    """

    PLAN_PAGE: ClassVar[str] = "parallel-plan.md"
    BRANCH: ClassVar[str] = "develop"
    PAUSE_ENV: ClassVar[str] = "HS_BOARD_PAUSE_S"
    ALREADY_LINKED: ClassVar[Pattern[str]] = re.compile(
        r"already been taken|already exists|already a sub-issue|duplicate sub-issue|closed by another request",
        re.IGNORECASE,
    )
    STATUSES: ClassVar[List[Tuple[str, str, str, str]]] = [
        ("backlog", "📥 Backlog", "GRAY", "Waits for a prerequisite ticket"),
        ("ready", "✅ Ready", "BLUE", "Every prerequisite merged: can start"),
        ("planned", "📝 Planned", "PURPLE", "PLAN.md written, awaits approval"),
        ("running", "🔄 Running", "YELLOW", "The agents work in its worktree"),
        ("review", "👀 In review", "ORANGE", "Pull request open, CI running"),
        ("done", "🏁 Done", "GREEN", "Merged into develop"),
    ]
    DEFAULT_OPTIONS: ClassVar[Dict[str, str]] = {"Todo": "backlog", "In Progress": "running", "Done": "done"}
    LABELS: ClassVar[Dict[str, Tuple[str, str]]] = {
        "type:phase": ("0f172a", "A phase of the roadmap"),
        "type:epic": ("475569", "An epic of a phase"),
        "type:ticket": ("94a3b8", "A roadmap ticket, worked by the harness"),
        "size:S": ("d1fae5", "Small ticket"),
        "size:M": ("fef3c7", "Medium ticket"),
        "size:L": ("fee2e2", "Large ticket"),
        "critical-path": ("b91c1c", "On the critical path of the parallel plan"),
        "field": ("b45309", "Acceptance needs a partner, a real company or a certification"),
    }
    VIEWS: ClassVar[List[Tuple[str, str, str]]] = [
        ("🗂️ Tickets board", "BOARD_LAYOUT", 'label:"type:ticket"'),
        ("📋 All issues", "TABLE_LAYOUT", ""),
    ]
    ICON: ClassVar[Dict[str, str]] = {s[0]: s[1].split()[0] for s in STATUSES}

    def __init__(self, paths: Optional[RoadmapPaths] = None, logger: Optional[Logger] = None) -> None:
        """Read the identity of the repository and find the board's files.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()
        self.harness = self.paths.harness
        self.root = self.paths.root
        self.roadmap = self.paths.roadmap
        self.roadmap_path = self.paths.ROADMAP_PATH
        self.identity: Dict[str, str] = json.loads(
            (self.harness / ".claude" / "harness.json").read_text(encoding="utf-8")
        )
        self.main = TicketGit().main_checkout(self.root)
        self.state_file = self.main / ".claude" / "github.json"
        self.cache_dir = (
            Path(
                subprocess.run(
                    ["git", "-C", str(self.root), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.strip()
            )
            / "erp"
        )
        self.cache = self.cache_dir / "board.json"
        self.items = self.cache_dir / "board-items.json"
        self.repo = self.identity["repo"]
        self.owner, self.name = self.repo.split("/", 1)
        self.owner_field = "organization" if self.identity.get("owner_type") == "organization" else "user"
        self.product = self.identity.get("product", self.name)
        self.tree = f"https://github.com/{self.repo}/blob/{self.BRANCH}/"
        self.blob = f"{self.tree}{self.roadmap_path}/"
        self.project_title = self.identity["project_title"]
        self.pause_s = float(os.environ.get(self.PAUSE_ENV, "1.0"))
        self.logger.debug("The board of %s reads the roadmap of %s.", self.repo, self.root)
