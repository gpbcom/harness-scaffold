from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.handoffs.handoff_validator import HandoffValidator
from bootstrap_harness.team.handoffs.models.exceptions import SETeamHandoffError
from bootstrap_harness.team.team_record import TeamRecord


class HandoffStore:
    """The handoff files of a role: ``handoffs/<nn>.json`` in the team record.

    Attributes:
        SUBMITTED (str): The state of a handoff just submitted.
        record (TeamRecord): The team record.
        validator (HandoffValidator): Checks the shape of a handoff.
        logger (Logger): Logger instance.
    """

    SUBMITTED: ClassVar[str] = "Submitted"

    def __init__(
        self,
        record: Optional[TeamRecord] = None,
        validator: Optional[HandoffValidator] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the store.

        Args:
            record (Optional[TeamRecord]): The team record. Defaults to a new one.
            validator (Optional[HandoffValidator]): Checks the shape of a handoff. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.record = record if record else TeamRecord()
        self.validator = validator if validator else HandoffValidator()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def now(self) -> str:
        """Return the current UTC time as an ISO 8601 string.

        Returns:
            str: The time, to the second.
        """
        return datetime.now(UTC).isoformat(timespec="seconds")

    def numbered(self, top: Path, ticket: str, role: str) -> List[Path]:
        """Return the handoff files of a role, oldest first.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            List[Path]: The files.
        """
        self.logger.debug("Return the handoff files of a role, oldest first.")
        folder = self.record.handoffs_dir(top, ticket, role)
        return sorted(folder.glob("*.json")) if folder.is_dir() else []

    def read(self, path: Path) -> JsonTypes.Object:
        """Return the handoff stored at a path.

        Args:
            path (Path): The file.

        Returns:
            JsonTypes.Object: The handoff.

        Raises:
            SETeamHandoffError: When the file is not a JSON object.
        """
        loaded = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            self.logger.error("The stored handoff %s is not a JSON object.", path)
            raise SETeamHandoffError(f"The stored handoff {path} is not a JSON object.")
        handoff: JsonTypes.Object = loaded
        return handoff

    def write(self, path: Path, handoff: JsonTypes.Object) -> None:
        """Write a handoff at a path.

        Args:
            path (Path): The file.
            handoff (JsonTypes.Object): The handoff.
        """
        path.write_text(json.dumps(handoff, indent=2) + "\n", encoding="utf-8")

    def submit(self, top: Path, ticket: str, file: str) -> JsonTypes.Object:
        """Store the handoff of a file as its role's next ``handoffs/<nn>.json``.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            file (str): The handoff file the worker wrote.

        Returns:
            JsonTypes.Object: The ``role``, ``number`` and ``state`` printed.

        Raises:
            SETeamHandoffError: When the file cannot be read or is not a handoff.
        """
        try:
            loaded = json.loads(Path(file).read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.error("The handoff file %s cannot be read as JSON.", file)
            raise SETeamHandoffError(f"The handoff file {file} cannot be read as JSON.") from error
        handoff = self.validator.validate(loaded)
        role = str(handoff["role"])
        folder = self.record.handoffs_dir(top, ticket, role)
        folder.mkdir(parents=True, exist_ok=True)
        number = len(self.numbered(top, ticket, role)) + 1
        handoff["number"] = number
        handoff["handed_over_at"] = self.now()
        handoff["state"] = self.SUBMITTED
        self.write(folder / f"{number:02d}.json", handoff)
        self.logger.info("Stored handoff %d of %s.", number, role)
        return {"role": role, "number": number, "state": self.SUBMITTED}
