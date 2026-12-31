from __future__ import annotations

# Standard library imports
import json
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.models.json_types import JsonTypes


class FullBaseline:
    """The last full run of a ticket's checks, in ``<git common dir>/erp/<ID>/full-run.json``, that a selection follows.

    Attributes:
        FILE_NAME (str): The record, in the ticket's state folder.
        SAME_PARTS (Tuple[str, ...]): The parts of the verdict key a selection needs unchanged since the full run:
            the commit of ``origin/develop``, the code of the checks and the tools on the ``PATH``.
        runner (CheckCommands): Runs git.
        repository (CheckRepository): Finds git's common directory.
        logger (Logger): Logger instance.

    Notes:
        - A full run that judged the code (every code check ran, none timed out or failed on the environment) records
          the tree it judged and the files its failed checks named; each selected round adds the files its own
          failures name. Any other full run removes the record, so no later round follows an older one.
        - **What a selected round judges** is the files that differ between that tree and the tree of the round
          (``git diff-tree``), with every file a failure named since: a test that failed in the full run is run again
          even when no fix touched it.
        - The record is no verdict: it is never reused as one, and ``verified.json`` keeps only full verdicts.
    """

    FILE_NAME: ClassVar[str] = "full-run.json"
    SAME_PARTS: ClassVar[Tuple[str, ...]] = ("develop", "script", "tools")

    def __init__(
        self,
        runner: Optional[CheckCommands] = None,
        repository: Optional[CheckRepository] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the record's access.

        Args:
            runner (Optional[CheckCommands]): Runs git. Defaults to a new one.
            repository (Optional[CheckRepository]): Finds git's common directory. Defaults to one on ``runner``.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.repository = repository if repository else CheckRepository(self.runner)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, ticket: str) -> Optional[JsonTypes.Object]:
        """Read the record of the ticket's last full run.

        Args:
            ticket (str): The ticket ID.

        Returns:
            Optional[JsonTypes.Object]: The record, or None when there is none or it does not parse.
        """
        path = self.path(ticket)
        if path is None or not path.is_file():
            self.logger.debug("%s has no full run to follow.", ticket)
            return None
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            self.logger.warning("The full run of %s cannot be read: %s.", ticket, type(error).__name__)
            return None
        return record if isinstance(record, dict) else None

    def _write(self, ticket: str, record: JsonTypes.Object) -> None:
        """Write the record of the ticket's last full run.

        Args:
            ticket (str): The ticket ID.
            record (JsonTypes.Object): The record.
        """
        path = self.path(ticket)
        if path is None:
            self.logger.debug("No git common directory: the full run of %s is not recorded.", ticket)
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
        self.logger.info("Recorded the full run of %s on the tree %s.", ticket, str(record.get("tree"))[:12])

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, ticket: str) -> Optional[Path]:
        """Return ``<git common dir>/erp/<ID>/full-run.json``.

        Args:
            ticket (str): The ticket ID.

        Returns:
            Optional[Path]: The record, or None outside a repository.
        """
        common = self.repository.common_dir()
        return common / self.repository.STATE_FOLDER / ticket / self.FILE_NAME if common is not None else None

    def clear(self, ticket: str) -> None:
        """Remove the record of the ticket's last full run, so that no selection follows it.

        Args:
            ticket (str): The ticket ID.
        """
        path = self.path(ticket)
        if path is not None and path.is_file():
            path.unlink()
            self.logger.info("Removed the full run of %s: the next selection runs the whole suite.", ticket)

    def record(self, ticket: str, key: Dict[str, str], open_files: List[str]) -> None:
        """Record a full run that judged the code: the parts of its key, and the files its failures named.

        Args:
            ticket (str): The ticket ID.
            key (Dict[str, str]): The key of what the run judged (``VerdictKey.verify_key``).
            open_files (List[str]): The files its failed code checks named.
        """
        if not key.get("tree"):
            self.logger.warning("The tree of %s is not known: its full run is not recorded.", ticket)
            self.clear(ticket)
            return
        record: JsonTypes.Object = {part: key.get(part, "") for part in ("tree", *self.SAME_PARTS)}
        record["at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        opened: List[JsonTypes.Value] = [*sorted(set(open_files))]
        record["open"] = opened
        self._write(ticket, record)

    def add_open(self, ticket: str, open_files: List[str]) -> None:
        """Add the files a selected round's failures named to the record, for the rounds after it.

        Args:
            ticket (str): The ticket ID.
            open_files (List[str]): The files.
        """
        record = self._read(ticket)
        if record is None:
            self.logger.debug("%s has no full run to add failures to.", ticket)
            return
        listed = record.get("open")
        known = [str(name) for name in listed] if isinstance(listed, list) else []
        opened: List[JsonTypes.Value] = [*sorted({*known, *open_files})]
        record["open"] = opened
        self._write(ticket, record)

    def since(self, ticket: str, key: Dict[str, str]) -> Tuple[Optional[List[str]], str]:
        """Return the files a selected round judges: those changed since the last full run, and those failed since it.

        Args:
            ticket (str): The ticket ID.
            key (Dict[str, str]): The key of what the round judges.

        Returns:
            Tuple[Optional[List[str]], str]: The files, or None when the whole suite must run, and what they were
            listed from, or why the whole suite runs.
        """
        record = self._read(ticket)
        if record is None:
            return None, "no full run of this build run to compare with"
        changed = [part for part in self.SAME_PARTS if record.get(part) != key.get(part, "")]
        if changed:
            names = {"develop": "origin/develop", "script": "the code of the checks", "tools": "the tools on the PATH"}
            self.logger.info("%s: %s changed since the last full run.", ticket, changed[0])
            return None, f"{names[changed[0]]} changed since the full run of {record.get('at')}"
        tree = key.get("tree", "")
        code, out = self.runner.run(
            ["git", "diff-tree", "-r", "--no-renames", "--name-only", str(record.get("tree")), tree],
            self.repository.ROOT,
        )
        if not tree or code != 0:
            self.logger.warning("%s: the files changed since the last full run cannot be listed.", ticket)
            return None, "the files changed since the last full run cannot be listed"
        listed = record.get("open")
        failed = [str(name) for name in listed] if isinstance(listed, list) else []
        files = sorted({line.strip() for line in out.splitlines() if line.strip()} | set(failed))
        self.logger.info("%s: %d files to judge since the full run of %s.", ticket, len(files), record.get("at"))
        return files, (
            f"{len(files)} files changed or failed since the full run of {record.get('at')} on the tree "
            f"{str(record.get('tree'))[:12]}"
        )
