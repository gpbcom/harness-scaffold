from __future__ import annotations

# Standard library imports
import json
import os
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, cast

# First-party imports
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.models.json_types import JsonTypes


class BoardState:
    """What the board knows about GitHub: the issues, links and cards, in memory and in the two files that hold them.

    Attributes:
        config (BoardConfig): Where the board lives.
        data (JsonTypes.Object): The state as the JSON holds it, which the typed views below read and change.
        logger (Logger): Logger instance.

    Notes:
        - **The card moves kept pending after a refused write** (``pending``) live in the local cache only, beside the
          columns, and never in the tracked ``.claude/github.json``: a move never changes a tracked file (BR-F6-02).
        - **The done tickets of the last complete sync** (``placed``) live in the local cache too: ``MergeFollower``
          starts a sync when a ticket is done and not among them (L-93).
        - **The columns and the closed issues change with every ticket run**, so they live in the local cache
          ``.git/erp/board-items.json``, never in the tracked ``.claude/github.json`` (TKT-17). A column still written
          in an older tracked state is read as the cache until the local one knows better.
        - The views (``issues``, ``items``...) are the objects of ``data`` itself: a change to one is a change to the
          state that ``save`` writes.
        - **Each file is replaced in one step, never emptied then written**: since a sync runs in the background after
          each merge (L-93), another command or the status line may read a file at any moment. On #335, CI read an empty
          ``board-items.json`` and failed.
    """

    def __init__(self, config: Optional[BoardConfig] = None, logger: Optional[Logger] = None) -> None:
        """Read the board's state: what exists on GitHub (tracked), each card's column and the closed issues.

        Args:
            config (Optional[BoardConfig]): Where the board lives. Defaults to the environment's repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config if config else BoardConfig()
        data: JsonTypes.Object = {
            "repo": self.config.repo,
            "milestones": {},
            "issues": {},
            "subissues": [],
            "blocked": [],
            "items": {},
            "closed": [],
        }
        if self.config.state_file.is_file():
            data = json.loads(self.config.state_file.read_text(encoding="utf-8"))
        local = json.loads(self.config.items.read_text(encoding="utf-8")) if self.config.items.is_file() else {}
        items = cast(Dict[str, Dict[str, str]], data.setdefault("items", {}))
        for ident, status in local.get("items", {}).items():
            item = items.setdefault(ident, {})
            item["status"] = status
        closed = cast(List[str], data.get("closed", []))
        data["closed"] = sorted(set(closed) | set(local.get("closed", [])))
        data["pending"] = dict(local.get("pending", {}))
        data["placed"] = list(local.get("placed", []))
        self.data = data
        self.logger.debug("Read the state of the board of %s.", self.config.repo)

    ############################
    # Internal Helpers Methods #
    ############################

    def _write(self, path: Path, text: str) -> None:
        """Replace a file in one step: a reader finds the old text or the new one, never a part of it.

        Args:
            path (Path): The file.
            text (str): Its new text.
        """
        temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        try:
            temporary.write_text(text, encoding="utf-8")
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        self.logger.debug("Replaced %s.", path)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def milestones(self) -> Dict[str, int]:
        """The number of each phase's milestone.

        Returns:
            Dict[str, int]: The milestone number of each phase ID.
        """
        return cast(Dict[str, int], self.data["milestones"])

    @property
    def issues(self) -> Dict[str, JsonTypes.Object]:
        """The number, node ID and database ID of each issue, by phase, epic or ticket ID.

        Returns:
            Dict[str, JsonTypes.Object]: The issue numbers and IDs, by phase, epic or ticket ID.
        """
        return cast(Dict[str, JsonTypes.Object], self.data["issues"])

    @property
    def subissues(self) -> List[List[str]]:
        """The ``[parent, child]`` pairs already linked as sub-issues.

        Returns:
            List[List[str]]: The linked ``[parent, child]`` pairs.
        """
        return cast(List[List[str]], self.data["subissues"])

    @property
    def blocked(self) -> List[List[str]]:
        """The ``[ticket, prerequisite]`` pairs already linked as blocked by.

        Returns:
            List[List[str]]: The linked ``[ticket, prerequisite]`` pairs.
        """
        return cast(List[List[str]], self.data["blocked"])

    @property
    def items(self) -> Dict[str, Dict[str, str]]:
        """The project item ID and column of each card.

        Returns:
            Dict[str, Dict[str, str]]: The project item ID and column of each card, by issue ID.
        """
        return cast(Dict[str, Dict[str, str]], self.data["items"])

    @property
    def closed(self) -> List[str]:
        """The issues and milestones already closed.

        Returns:
            List[str]: The IDs of the issues and milestones already closed.
        """
        return cast(List[str], self.data["closed"])

    @property
    def pending(self) -> Dict[str, str]:
        """The card moves kept pending after a refused write.

        Returns:
            Dict[str, str]: The column key by phase, epic or ticket ID, a view that ``save`` writes to the local cache.
        """
        return cast(Dict[str, str], self.data["pending"])

    @property
    def placed(self) -> List[str]:
        """The tickets that were done when a sync last placed every card.

        Returns:
            List[str]: The ticket IDs, a view that ``save`` writes to the local cache.
        """
        return cast(List[str], self.data["placed"])

    @property
    def project(self) -> JsonTypes.Object:
        """The project, with its ID, number, URL, Status field and Status options, empty before it exists.

        Returns:
            JsonTypes.Object: The project's facts, empty before the project exists.
        """
        return cast(JsonTypes.Object, self.data.get("project", {}))

    def has_project(self) -> bool:
        """Tell whether the state records a project.

        Returns:
            bool: Whether a project is recorded.
        """
        return bool(self.data.get("project"))

    def save(self) -> None:
        """Write what exists on GitHub to ``.claude/github.json``, the columns and pending moves to the local cache.

        Notes:
            - The tracked file never holds ``pending`` nor ``placed``, nor any column.
        """
        items = self.items
        tracked = dict(self.data)
        tracked.pop("pending", None)
        tracked.pop("placed", None)
        tracked["items"] = {k: {f: v for f, v in item.items() if f != "status"} for k, item in items.items()}
        tracked["closed"] = []
        self._write(self.config.state_file, json.dumps(tracked, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
        columns = {k: item["status"] for k, item in items.items() if isinstance(item, dict) and "status" in item}
        self.config.cache_dir.mkdir(parents=True, exist_ok=True)
        self._write(
            self.config.items,
            json.dumps(
                {
                    "items": columns,
                    "closed": self.data.get("closed", []),
                    "pending": self.pending,
                    "placed": self.placed,
                },
                indent=1,
                sort_keys=True,
            )
            + "\n",
        )
        self.logger.debug("Saved the state of the board.")

    def write_cache(self, statuses: Dict[str, str], titles: Dict[str, str]) -> None:
        """Write the local cache of the board that the status line reads, ``.git/erp/board.json``.

        Args:
            statuses (Dict[str, str]): The column of each phase, epic and ticket.
            titles (Dict[str, str]): The title of each ticket.
        """
        self.config.cache_dir.mkdir(parents=True, exist_ok=True)
        numbers = {k: v["number"] for k, v in cast(Dict[str, JsonTypes.Object], self.data.get("issues", {})).items()}
        project = cast(JsonTypes.Object, self.data.get("project", {}))
        self._write(
            self.config.cache,
            json.dumps(
                {
                    "status": statuses,
                    "numbers": numbers,
                    "titles": titles,
                    "project": project.get("url", ""),
                    "updated": time.strftime("%Y-%m-%d %H:%M"),
                },
                ensure_ascii=False,
            ),
        )
        self.logger.debug("Wrote the cache of the board.")
