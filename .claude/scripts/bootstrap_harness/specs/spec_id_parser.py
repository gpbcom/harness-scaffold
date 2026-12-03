from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Optional


class SpecIdParser:
    """The IDs of SimpleERP's specification pages, as the page titles and the page file names write them.

    Attributes:
        SPEC_ID (re.Pattern[str]): An ID as the page titles write it, anywhere in a text.
        FILE_ID (re.Pattern[str]): The file name of a page that carries an ID.

    Notes:
        - An ID is written as the page titles write it: ``UC-F6-01``, ``S-F6-L01``, ``BR-F6-01``, ``E-F6-01``,
          ``FL-F6-01`` (feature number not padded), ``REQ-T01-01``, ``S-T01-01``, ``UC-SC01-01`` (padded), ``D438``,
          ``D9``.
        - Its page file name starts with the same parts in lower case, the feature number padded to two digits:
          ``uc-f06-01-<slug>.md``, ``req-t01-01-<slug>.md``, ``d09-<slug>.md``. Harness-Scaffold does not pad them
          (``uc-f1-01-<slug>.md``, ``d8-<slug>.md``), and both are read.
        - The parser is silent, because it runs for every ID and every page.
    """

    SPEC_ID: ClassVar[re.Pattern[str]] = re.compile(
        r"(?<![\w-])(?:(UC|S|BR|E|FL|REQ|I)-(F\d{1,2}|T\d{2}|SC\d{2})-([A-Z]?\d{2})|D(\d{1,4}))(?![\w-])"
    )
    FILE_ID: ClassVar[re.Pattern[str]] = re.compile(
        r"^(?:(uc|s|br|e|fl|req|i)-(f\d{1,2}|t\d{2}|sc\d{2})-([a-z]?\d{2})|d(\d{1,4}))-[^/]*\.md$"
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _canonical(self, kind: str, owner: str, number: str, decision: str) -> str:
        """Return the ID as the page titles write it, from the parts of an ID or of a file name.

        Args:
            kind (str): The kind of page (``UC``, ``br``...), empty for a decision.
            owner (str): The feature, capability or sector (``F06``, ``t01``...), empty for a decision.
            number (str): The number of the page within its owner, empty for a decision.
            decision (str): The number of a decision, empty for any other page.

        Returns:
            str: The canonical ID, such as ``UC-F6-01`` or ``D9``.

        Notes:
            - Runs for every event: its outcome is logged by the index that reads the IDs.
        """
        if decision:
            return f"D{int(decision)}"
        owner = owner.upper()
        if owner.startswith("F"):
            owner = f"F{int(owner[1:])}"
        return f"{kind.upper()}-{owner}-{number.upper()}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, spec_id: str) -> Optional[str]:
        """Return the canonical text of an ID (``UC-F06-01`` gives ``UC-F6-01``).

        Args:
            spec_id (str): The text to read.

        Returns:
            Optional[str]: The canonical ID, or ``None`` when the text is not an ID.

        Notes:
            - Runs for every event: its outcome is logged by the index that reads the IDs.
        """
        match = self.SPEC_ID.fullmatch(spec_id.strip())
        return self._canonical(*(part or "" for part in match.groups())) if match else None

    def id_of(self, path: Path) -> Optional[str]:
        """Return the ID of a specification page from its file name.

        Args:
            path (Path): The page.

        Returns:
            Optional[str]: The canonical ID, or ``None`` when the name carries no ID.

        Notes:
            - Runs for every event: its outcome is logged by the index that reads the IDs.
        """
        match = self.FILE_ID.match(path.name)
        return self._canonical(*(part or "" for part in match.groups())) if match else None
