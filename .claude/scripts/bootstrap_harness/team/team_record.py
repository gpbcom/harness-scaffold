from __future__ import annotations

# Standard library imports
import fcntl
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.paths.plan_file_globs import PlanFileGlobs
from bootstrap_harness.team.models.exceptions import SETeamRecordError
from bootstrap_harness.team.team_git import TeamGit


class TeamRecord:
    """The record of a ticket's team: the formats, paths and ownership lookup every part of the team shares.

    Attributes:
        TEAM_FOLDER (str): The folder of the team under the ticket's folder.
        TEAM_FILE (str): The team record.
        MARKER_FILE (str): The role marker in a worktree's own git directory.
        CHECKS_FILE (str): The checks of a role.
        BLOCKERS_FILE (str): The blockers of a role.
        HANDOFFS_FOLDER (str): The handoffs of a role.
        STATE_FOLDER (str): The folder of the harness state in the git common directory.
        SLUG_PATTERN (re.Pattern[str]): What a slug replaces with a dash.
        git (TeamGit): Runs git.
        globs (PlanFileGlobs): The reading of file entries that the gate shares.
        logger (Logger): Logger instance.

    Notes:
        - The state lives in the git common directory, so that every worktree of the team reads the same files.
        - ``append_entry`` holds an exclusive ``fcntl`` lock, so that two workers never lose an entry.
    """

    TEAM_FOLDER: ClassVar[str] = "team"
    TEAM_FILE: ClassVar[str] = "team.json"
    MARKER_FILE: ClassVar[str] = "erp-team-role.json"
    CHECKS_FILE: ClassVar[str] = "checks.json"
    BLOCKERS_FILE: ClassVar[str] = "blockers.json"
    HANDOFFS_FOLDER: ClassVar[str] = "handoffs"
    STATE_FOLDER: ClassVar[str] = "erp"
    SLUG_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"[^a-z0-9]+")

    def __init__(
        self,
        git: Optional[TeamGit] = None,
        globs: Optional[PlanFileGlobs] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the record reader.

        Args:
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            globs (Optional[PlanFileGlobs]): Reads file entries. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TeamGit()
        self.globs = globs if globs else PlanFileGlobs()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def role_slug(self, role: str) -> str:
        """Return a role in lower case, each run of characters other than a-z and 0-9 becoming one dash.

        Args:
            role (str): The role.

        Returns:
            str: The slug.
        """
        return self.SLUG_PATTERN.sub("-", role.lower()).strip("-")

    def branch_name(self, ticket: str, role: str) -> str:
        """Return the branch of a role, ``team/<ID>/<slug>``.

        Args:
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            str: The branch.
        """
        return f"team/{ticket}/{self.role_slug(role)}"

    def worktree_path(self, main: Path, ticket: str, role: str) -> Path:
        """Return the worktree of a role, beside the main checkout.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            Path: The worktree.
        """
        return main.parent / f"{main.name}-team" / ticket / self.role_slug(role)

    def team_dir(self, top: Path, ticket: str) -> Path:
        """Return the folder of the ticket's team record, in the git common directory.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.

        Returns:
            Path: The folder.
        """
        return self.git.common_dir(top) / self.STATE_FOLDER / ticket / self.TEAM_FOLDER

    def role_dir(self, top: Path, ticket: str, role: str) -> Path:
        """Return the folder of one role under the team folder.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            Path: The folder.
        """
        return self.team_dir(top, ticket) / self.role_slug(role)

    def checks_path(self, top: Path, ticket: str, role: str) -> Path:
        """Return the ``checks.json`` of a role.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            Path: The file.
        """
        return self.role_dir(top, ticket, role) / self.CHECKS_FILE

    def blockers_path(self, top: Path, ticket: str, role: str) -> Path:
        """Return the ``blockers.json`` of a role.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            Path: The file.
        """
        return self.role_dir(top, ticket, role) / self.BLOCKERS_FILE

    def handoffs_dir(self, top: Path, ticket: str, role: str) -> Path:
        """Return the ``handoffs/`` folder of a role.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            Path: The folder.
        """
        return self.role_dir(top, ticket, role) / self.HANDOFFS_FOLDER

    def save_team(self, top: Path, ticket: str, record: JsonTypes.Object) -> Path:
        """Write the team record as ``team.json``.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            record (JsonTypes.Object): The record.

        Returns:
            Path: The file written.
        """
        directory = self.team_dir(top, ticket)
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / self.TEAM_FILE
        path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        self.logger.info("Wrote the team record of %s.", ticket)
        return path

    def load_team(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Return the team record of a ticket.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The record.

        Raises:
            SETeamRecordError: When the file is missing or invalid.
        """
        path = self.team_dir(top, ticket) / self.TEAM_FILE
        if not path.is_file():
            self.logger.error("The team record of %s does not exist.", ticket)
            raise SETeamRecordError(f"The team record of {ticket} does not exist at {path}.")
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.error("The team record of %s cannot be read.", ticket)
            raise SETeamRecordError(f"The team record of {ticket} at {path} cannot be read.") from error
        if not isinstance(loaded, dict):
            self.logger.error("The team record of %s is not a JSON object.", ticket)
            raise SETeamRecordError(f"The team record of {ticket} at {path} is not a JSON object.")
        record: JsonTypes.Object = loaded
        return record

    def owner_of(self, path: str, ownership: Dict[str, List[str]]) -> Optional[str]:
        """Return the role that owns a path, reading each entry through ``PlanFileGlobs.covers``.

        Args:
            path (str): The path.
            ownership (Dict[str, List[str]]): The files of each role.

        Returns:
            Optional[str]: The role, or ``None`` when no role owns the path.
        """
        self.logger.debug("Return the role that owns a path.")
        for role, entries in ownership.items():
            for entry in entries:
                if self.globs.covers(entry, path):
                    return role
        return None

    def write_marker(self, top: Path, ticket: str, role: str) -> Path:
        """Write the role marker in the worktree's own git directory.

        Args:
            top (Path): The top of the worktree.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            Path: The marker.
        """
        path = self.git.git_dir(top) / self.MARKER_FILE
        path.write_text(json.dumps({"ticket": ticket, "role": role}) + "\n", encoding="utf-8")
        self.logger.debug("Wrote the marker of %s in %s.", role, top)
        return path

    def read_marker(self, top: Path) -> Optional[Dict[str, str]]:
        """Return the role marker of a checkout.

        Args:
            top (Path): The top of the checkout.

        Returns:
            Optional[Dict[str, str]]: The marker, or ``None`` when the checkout has none.
        """
        path = self.git.git_dir(top) / self.MARKER_FILE
        if not path.is_file():
            return None
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.logger.debug("The marker %s cannot be read.", path)
            return None
        if not isinstance(loaded, dict):
            return None
        marker: Dict[str, str] = loaded
        return marker

    def read_entries(self, path: Path) -> List[JsonTypes.Object]:
        """Return the entries of a JSON list file.

        Args:
            path (Path): The file.

        Returns:
            List[JsonTypes.Object]: The entries, empty when the file does not exist.
        """
        self.logger.debug("Return the entries of a JSON list file.")
        if not path.is_file():
            return []
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            return []
        entries: List[JsonTypes.Object] = json.loads(text)
        return entries

    def append_entry(self, path: Path, entry: JsonTypes.Object) -> None:
        """Append an entry to a JSON list file, under an exclusive ``fcntl`` lock.

        Args:
            path (Path): The file.
            entry (JsonTypes.Object): The entry.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path.with_name(path.name + ".lock"), "w", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                entries = self.read_entries(path)
                entries.append(entry)
                path.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)
        self.logger.debug("Appended an entry to %s.", path.name)
