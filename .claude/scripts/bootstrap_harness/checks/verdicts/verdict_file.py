from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.models.check_entry import CheckEntry
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.checks.models.exceptions import SEVerdictFileError
from bootstrap_harness.models.json_types import JsonTypes


class VerdictFile:
    """The done check's one verdict file, ``docs/tickets/<ID>/tests-evidences/verdict.json`` (REQ-T06-12).

    Attributes:
        FILE_NAME (str): The name of the verdict file.
        PAGE_SIZE_CHARS (int): The default size of a page, in characters of JSON.
        COMMAND_CHARS_MAX (int): The longest command a page shows, in characters; a longer one is cut.
        repository (Path): The root of the checkout the file is written in.
        logger (Logger): Logger instance.

    Notes:
        - A verdict printed on screen is cut when it is long, and the failures at its end are lost (REQ-T06-12): the
          verdict is written whole in this file, beside the full outputs it points to, and read in pages.
        - **A page never cuts a check in two**: a check bigger than the page is alone in it.
        - **A page shows a command of at most ``COMMAND_CHARS_MAX`` characters**: a check run on every file of a
          large ticket has a command line of tens of kilobytes, which no reader of the page can see whole. Its
          failures are never cut, and the file itself keeps the whole command.
        - The file holds when each command ran and how long (``started``, ``ended``, ``duration_s``, only on a check
          whose command ran) and the run's wait for a heavy-work slot (``slot_wait_s``), so that the time of a verifier
          is measured (TKT-30); the routes of its failures (REQ-T06-10) are the same each time it is read.
    """

    FILE_NAME: ClassVar[str] = "verdict.json"
    PAGE_SIZE_CHARS: ClassVar[int] = 20000
    COMMAND_CHARS_MAX: ClassVar[int] = 1000

    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the verdict file's access.

        Args:
            repository (Optional[Path]): The root of the checkout. Defaults to ``CheckRepository.ROOT``.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository else CheckRepository.ROOT
        self.logger = logger if logger else getLogger(__name__)

    ###########################
    # Internal Helpers Methods #
    ###########################

    def _shown(self, check: JsonTypes.Value) -> JsonTypes.Value:
        """Return a check as a page shows it, its command cut to ``COMMAND_CHARS_MAX`` characters.

        Args:
            check (JsonTypes.Value): A check of the verdict file.

        Returns:
            JsonTypes.Value: The check, unchanged when its command is short enough.
        """
        command = check.get("command") if isinstance(check, dict) else None
        if not isinstance(check, dict) or not isinstance(command, str) or len(command) <= self.COMMAND_CHARS_MAX:
            return check
        hidden = len(command) - self.COMMAND_CHARS_MAX
        self.logger.debug("Cut the command of the check %s by %d characters.", check.get("name"), hidden)
        shown = dict(check)
        shown["command"] = (
            f"{command[: self.COMMAND_CHARS_MAX]} ... "
            f"({hidden} more characters, the whole command is in the verdict file)"
        )
        return shown

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, ticket: str) -> Path:
        """Return the path of the ticket's verdict file.

        Args:
            ticket (str): The ticket ID.

        Returns:
            Path: ``docs/tickets/<ID>/tests-evidences/verdict.json`` under the repository.
        """
        return self.repository / "docs" / "tickets" / ticket / "tests-evidences" / self.FILE_NAME

    def clear(self, ticket: str) -> None:
        """Delete the ticket's verdict file when it is there.

        Args:
            ticket (str): The ticket ID.
        """
        path = self.path(ticket)
        if path.is_file():
            path.unlink()
            self.logger.info("Cleared the verdict file %s.", path)
        else:
            self.logger.debug("No verdict file to clear for %s.", ticket)

    def write(
        self, ticket: str, verdict: JsonTypes.Object, entries: List[CheckEntry], slot_wait_s: Optional[float] = None
    ) -> Path:
        """Write the verdict file whole.

        Args:
            ticket (str): The ticket ID.
            verdict (JsonTypes.Object): The verdict, with its ``passed`` and optional ``reused``, ``mode`` and
                ``selection``.
            entries (List[CheckEntry]): The checks, in order.
            slot_wait_s (Optional[float]): How long the run waited for a heavy-work slot, ``None`` when it took none.

        Returns:
            Path: The file written.
        """
        accepted = (CheckStatus.PASSED, CheckStatus.SKIPPED)
        document: JsonTypes.Object = {
            "ticket": ticket,
            "passed": bool(verdict.get("passed")) and all(entry.status in accepted for entry in entries),
            "checks": [entry.to_json() for entry in entries],
        }
        for name in ("reused", "mode", "selection"):
            if name in verdict:
                document[name] = verdict[name]
        if slot_wait_s is not None:
            document["slot_wait_s"] = slot_wait_s
        path = self.path(ticket)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document, indent=1) + "\n", encoding="utf-8")
        self.logger.info("Wrote the verdict of %s, with %d checks, to %s.", ticket, len(entries), path)
        return path

    def read(self, ticket: str) -> JsonTypes.Object:
        """Read the ticket's verdict file.

        Args:
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The verdict document.

        Raises:
            SEVerdictFileError: When the file is missing, is not JSON, or is not an object with a ``checks`` list.
        """
        path = self.path(ticket)
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            self.logger.error("Cannot read the verdict file %s: %s.", path, type(error).__name__)
            raise SEVerdictFileError(
                f"Cannot read the verdict file {path}. "  # noqa: E501
                "Run the done check to write it."
            ) from error
        if not isinstance(document, dict) or not isinstance(document.get("checks"), list):
            self.logger.error("The verdict file %s holds no list of checks.", path)
            raise SEVerdictFileError(
                f"Invalid verdict file: {path}. "  # noqa: E501
                "Must be an object with a list of checks."
            )
        self.logger.debug("Read the verdict file %s.", path)
        return document

    def page(self, ticket: str, offset: int = 0, size_chars: Optional[int] = None) -> JsonTypes.Object:
        """Read one page of the verdict, made of whole checks.

        Args:
            ticket (str): The ticket ID.
            offset (int): The index of the first check of the page.
            size_chars (Optional[int]): The size of a page, ``PAGE_SIZE_CHARS`` by default.

        Returns:
            JsonTypes.Object: The page, with its ``checks``, the ``next_offset`` to read next, or ``None``, and the
            run's ``selection`` (TKT-6) when the file names one.

        Raises:
            SEVerdictFileError: When the file cannot be read, or the offset or the size is out of range.
        """
        size = self.PAGE_SIZE_CHARS if size_chars is None else size_chars
        document = self.read(ticket)
        checks = document["checks"]
        total = len(checks) if isinstance(checks, list) else 0
        if offset < 0 or offset > total:
            self.logger.error("The offset %d is out of the %d checks of %s.", offset, total, ticket)
            raise SEVerdictFileError(
                f"Invalid offset: {offset}. "  # noqa: E501
                f"Must be in [0, {total}]."
            )
        if size < 1:
            self.logger.error("The page size %d of %s is below 1.", size, ticket)
            raise SEVerdictFileError(
                f"Invalid size: {size}. "  # noqa: E501
                "Must be at least 1."
            )
        taken: List[JsonTypes.Value] = []
        used = 0
        if isinstance(checks, list):
            for check in (self._shown(check) for check in checks[offset:]):
                length = len(json.dumps(check))
                if taken and used + length > size:
                    break
                taken.append(check)
                used += length
        end = offset + len(taken)
        self.logger.debug("Page of %s from %d: %d of %d checks.", ticket, offset, len(taken), total)
        mode: JsonTypes.Object = {"mode": document["mode"]} if "mode" in document else {}
        shown: JsonTypes.Object = {
            **mode,
            "ticket": document.get("ticket", ticket),
            "passed": document.get("passed", False),
            "offset": offset,
            "size_chars": size,
            "total": total,
            "next_offset": end if end < total else None,
            "checks": taken,
        }
        if "selection" in document:
            shown["selection"] = document["selection"]
        return shown

    def routes(self, ticket: str) -> List[JsonTypes.Object]:
        """Return every failure of every check, in file order, each as written.

        Args:
            ticket (str): The ticket ID.

        Returns:
            List[JsonTypes.Object]: The failures, with their ``check``, ``file``, ``detail`` and ``environment``.

        Raises:
            SEVerdictFileError: When the file cannot be read.
        """
        found: List[JsonTypes.Object] = []
        checks = self.read(ticket)["checks"]
        if isinstance(checks, list):
            for check in checks:
                failures = check.get("failures") if isinstance(check, dict) else None
                if isinstance(failures, list):
                    found.extend(failure for failure in failures if isinstance(failure, dict))
        self.logger.debug("Found %d failures to route in the verdict of %s.", len(found), ticket)
        return found
