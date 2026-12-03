from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.models.exceptions import SEVerificationError
from bootstrap_harness.verification.storage.verification_git import VerificationGit


class VerificationStore:
    """The verification records of a ticket, in the git common directory (E-F25-22).

    Attributes:
        git (VerificationGit): Asks git.
        logger (Logger): Logger instance.

    Notes:
        One record per candidate commit lives in ``<git common dir>/erp/<ticket>/verifications/<n>.json``, with the
        evidence of its checks in ``.../erp/<ticket>/evidence/<n>/``. **Nothing is ever a tracked file.**
    """

    def __init__(self, git: Optional[VerificationGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the store.

        Args:
            git (Optional[VerificationGit]): Asks git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else VerificationGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def store_dir(self, top: Path, ticket: str) -> Path:
        """Return the folder holding the verification records of a ticket.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            Path: The folder.

        Raises:
            SEVerificationError: When the git common directory cannot be found.
        """
        done = self.git.git(top, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if done.returncode != 0:
            refusal = SEVerificationError("The git common directory cannot be found.")
            self.logger.error("%s", refusal)
            raise refusal
        return Path(done.stdout.strip()) / "erp" / ticket / "verifications"

    def load_all(self, top: Path, ticket: str) -> List[JsonTypes.Object]:
        """Return every record of a ticket in opening order.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            List[JsonTypes.Object]: The records.
        """
        folder = self.store_dir(top, ticket)
        if not folder.is_dir():
            self.logger.debug("The ticket %s has no verification folder.", ticket)
            return []
        files = sorted((path for path in folder.glob("*.json") if path.stem.isdigit()), key=lambda path: int(path.stem))
        records = [json.loads(path.read_text(encoding="utf-8")) for path in files]
        self.logger.debug("Read %d verification records of %s.", len(records), ticket)
        return records

    def latest(self, top: Path, ticket: str) -> Optional[JsonTypes.Object]:
        """Return the latest record of a ticket.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            Optional[JsonTypes.Object]: The record, or ``None`` when the ticket has none.
        """
        records = self.load_all(top, ticket)
        if not records:
            self.logger.debug("The ticket %s has no verification record.", ticket)
            return None
        return records[-1]

    def require_latest(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Return the latest record of a ticket, or refuse when it has none.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The record.

        Raises:
            SEVerificationError: When the ticket has no verification.
        """
        record = self.latest(top, ticket)
        if record is None:
            refusal = SEVerificationError(f"The ticket {ticket} has no verification.")
            self.logger.error("%s", refusal)
            raise refusal
        return record

    def save(self, top: Path, record: JsonTypes.Object) -> None:
        """Write a record to the store of its ticket, replacing the file as a whole.

        Args:
            top (Path): A checkout of the repository.
            record (JsonTypes.Object): The record.
        """
        folder = self.store_dir(top, str(record["ticket"]))
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{record['number']}.json"
        temporary = folder / f"{record['number']}.json.tmp"
        temporary.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        temporary.replace(target)
        self.logger.debug("Saved the verification %s of %s.", record["number"], record["ticket"])

    def repair_cycle(self, top: Path, ticket: str) -> int:
        """Return the number of the latest repair cycle opened for the ticket, or 0 when none was (BR-F25-28).

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            int: The cycle.

        Raises:
            SEVerificationError: When the repair state cannot be read.
        """
        path = self.store_dir(top, ticket).parent / "repairs.json"
        if not path.is_file():
            return 0
        try:
            return int(str(json.loads(path.read_text(encoding="utf-8")).get("cycle", 0)))
        except (OSError, ValueError) as error:
            refusal = SEVerificationError(f"The repair state cannot be read: {type(error).__name__}.")
            self.logger.error("%s", refusal)
            raise refusal from error
