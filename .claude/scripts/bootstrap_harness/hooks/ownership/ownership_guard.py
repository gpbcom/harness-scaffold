from __future__ import annotations

# Standard library imports
import subprocess
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.models.write_target import WriteTarget
from bootstrap_harness.hooks.pre_tool_use_guard import PreToolUseGuard
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.models.exceptions import SETeamRecordError
from bootstrap_harness.team.team_record import TeamRecord


class OwnershipGuard(PreToolUseGuard):
    """The PreToolUse guard on file writes: a team worker writes only the files its role owns (BR-F25-22).

    Attributes:
        WRITE_TOOLS (Tuple[str, ...]): The tools that write a file.
        record (TeamRecord): The team record: the markers, the ownership and the blockers of the workers.
        logger (Logger): Logger instance.

    Notes:
        - In a worktree that holds a worker marker (UC-F25-31, step 4), a write outside the worker's worktree or to a
          file the role does not own is refused, and recorded as a blocker in the role's ``blockers.json`` (error
          flow 4e).
        - **Without a marker it lets every write through**: outside team mode it never blocks.
    """

    WRITE_TOOLS: ClassVar[Tuple[str, ...]] = ("Write", "Edit", "MultiEdit", "NotebookEdit")

    def __init__(self, record: Optional[TeamRecord] = None, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            record (Optional[TeamRecord]): The team record. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.record = record if record else TeamRecord()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _top_above(self, folder: Path) -> Optional[Path]:
        """Return the git top of the nearest existing folder at or above a folder.

        Args:
            folder (Path): The folder.

        Returns:
            Optional[Path]: The resolved top, or ``None`` outside a repository.
        """
        existing = folder
        while not existing.exists() and existing != existing.parent:
            existing = existing.parent
        result = subprocess.run(
            ["git", "-C", str(existing), "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False
        )
        if result.returncode != 0 or not result.stdout.strip():
            self.logger.debug("The folder %s is outside a repository.", existing)
            return None
        return Path(result.stdout.strip()).resolve()

    def _target_of(self, payload: JsonTypes.Object) -> Optional[WriteTarget]:
        """Return the file a tool call writes.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload.

        Returns:
            Optional[WriteTarget]: The tool, the written path and the working folder, or ``None`` when it is no write.
        """
        tool = payload.get("tool_name")
        tool_input = payload.get("tool_input")
        if tool not in self.WRITE_TOOLS or not isinstance(tool_input, dict):
            self.logger.debug("The tool call is no write.")
            return None
        key = "notebook_path" if tool == "NotebookEdit" else "file_path"
        raw = tool_input.get(key)
        if not isinstance(raw, str) or not raw:
            self.logger.debug("The write names no file.")
            return None
        cwd = Path(str(payload.get("cwd") or ".")).resolve()
        path = Path(raw)
        return WriteTarget(str(tool), (path if path.is_absolute() else cwd / path), cwd)

    def _record_blocker(self, top: Path, marker: Dict[str, str], entry: JsonTypes.Object) -> None:
        """Append a refused write to the role's ``blockers.json``, and go on whatever happens.

        Args:
            top (Path): The top of the worker's worktree.
            marker (Dict[str, str]): The worker marker: its ticket and its role.
            entry (JsonTypes.Object): The blocker.
        """
        ticket = str(marker.get("ticket", ""))
        role = str(marker.get("role", ""))
        try:
            self.record.append_entry(self.record.blockers_path(top, ticket, role), entry)
        except (OSError, ValueError) as error:
            self.logger.info("The blocker of %s was not recorded (%s).", role, type(error).__name__)

    def _judge(self, top: Path, marker: Dict[str, str], target: WriteTarget) -> Optional[PreToolUseDecision]:
        """Return the refusal of a write by a marked worker.

        Args:
            top (Path): The top of the worker's worktree.
            marker (Dict[str, str]): The worker marker: its ticket and its role.
            target (WriteTarget): The write.

        Returns:
            Optional[PreToolUseDecision]: The refusal, or ``None`` when the role owns the file.
        """
        ticket = str(marker.get("ticket", ""))
        role = str(marker.get("role", ""))
        path = target.path
        owner: Optional[str] = None
        shown = str(path)
        try:
            relative = path.resolve().relative_to(top).as_posix()
        except ValueError:
            reason = f"{path} is outside the worktree of {role}, which writes only its own files (BR-F25-22)."
        else:
            shown = relative
            try:
                team = self.record.load_team(top, ticket)
            except (SETeamRecordError, OSError, ValueError):
                self.logger.warning("The team record of %s cannot be read: the write is refused.", ticket)
                return PreToolUseDecision(
                    "deny", f"The team record of {ticket} cannot be read, so {relative} is not written (BR-F25-22)."
                )
            ownership = team.get("ownership")
            if not isinstance(ownership, dict) or role not in ownership:
                self.logger.info("The team record of %s has no files for %s: the write is refused.", ticket, role)
                return PreToolUseDecision(
                    "deny", f"The team record of {ticket} has no files for {role}, so {relative} is not written."
                )
            owner = self.record.owner_of(relative, ownership)
            if owner == role:
                self.logger.debug("The role %s owns the file: the write is allowed.", role)
                return None
            if owner:
                reason = f"{relative} belongs to {owner}, not to {role} (BR-F25-22). Record it as a blocker."
            else:
                reason = f"No role owns {relative}, so {role} does not write it (BR-F25-22). Record it as a blocker."
        entry: JsonTypes.Object = {
            "file": shown,
            "tool": target.tool,
            "owner": owner,
            "at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        self.logger.info("The write of %s is refused: it is not owned.", role)
        self._record_blocker(top, marker, entry)
        return PreToolUseDecision("deny", reason)

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge one write of a tool call.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload: ``tool_name``, ``tool_input`` and ``cwd``.

        Returns:
            Optional[PreToolUseDecision]: A ``deny`` decision, or ``None`` to let the write through.
        """
        target = self._target_of(payload)
        if target is None:
            return None
        candidates: List[Optional[Path]] = [self._top_above(target.path.parent), self._top_above(target.cwd)]
        for top in candidates:
            if top is None:
                continue
            marker = self.record.read_marker(top)
            if marker:
                decision = self._judge(top, marker, target)
                self.logger.info("Judged a write of a marked worker: %s.", decision.decision if decision else "allow")
                return decision
        return None
