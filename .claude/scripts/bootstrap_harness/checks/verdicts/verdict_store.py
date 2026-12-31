from __future__ import annotations

# Standard library imports
import json
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.selection.suite_mode import SuiteMode
from bootstrap_harness.checks.verdicts.verdict_key import VerdictKey
from bootstrap_harness.models.json_types import JsonTypes


class VerdictStore:
    """The record of the last verdict that passed, in ``<git common dir>/erp/<ID>/verified.json`` (TKT-18).

    Attributes:
        VERIFIED_FILE (str): The record, in the ticket's state folder.
        DOCUMENT_CHECKS (Tuple[str, ...]): The checks of the ticket's documents, which are never reused.
        repository (CheckRepository): Finds git's common directory.
        logger (Logger): Logger instance.

    Notes:
        The push run after the person's code review checked the same code a minute after the last verify that passed
        (28 times in P0, LV-P0-13): the code checks are not run again while the key of what they judge is the same.
        With ``develop`` moving many times a day the whole key nearly always differed by the push run, so the push run
        also reuses the record when the ticket's own files and the code of the checks are those that passed
        (``VerdictKey.PUSH_PARTS``).
        **Only a verdict of the whole suite is recorded and reused** (TKT-6): a selected round judged only the tests
        its changes reach, so its verdict never stands for a full one.
    """

    VERIFIED_FILE: ClassVar[str] = "verified.json"
    DOCUMENT_CHECKS: ClassVar[Tuple[str, ...]] = ("ticket refs", "plan view")

    def __init__(self, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None:
        """Create the store.

        Args:
            repository (Optional[CheckRepository]): Finds git's common directory. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository else CheckRepository()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def verified_path(self, ticket: str, root: Optional[Path] = None) -> Optional[Path]:
        """Return ``<git common dir>/erp/<ID>/verified.json``, where the last verdict that passed is recorded.

        Args:
            ticket (str): The ticket ID.
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            Optional[Path]: The record, or None outside a repository.
        """
        common = self.repository.common_dir(root)
        if common is None:
            self.logger.debug("No git common directory: %s has no verdict record.", ticket)
            return None
        return common / self.repository.STATE_FOLDER / ticket / self.VERIFIED_FILE

    def recorded_verdict(
        self, ticket: str, key: Dict[str, str], root: Optional[Path] = None
    ) -> Optional[JsonTypes.Object]:
        """Return the recorded verdict of the code checks when it passed with the same key.

        Args:
            ticket (str): The ticket ID.
            key (Dict[str, str]): The key of what the checks judge now.
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            Optional[JsonTypes.Object]: The record, or None when there is none for this key, or it is no full verdict.
        """
        path = self.verified_path(ticket, root)
        if path is None or not path.is_file() or not key.get("tree"):
            return None
        try:
            recorded = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            self.logger.debug("%s does not parse: it is not reused.", path)
            return None
        if isinstance(recorded, dict) and recorded.get("selection", SuiteMode.FULL) != SuiteMode.FULL:
            self.logger.warning("%s records a verdict of a selection: it is never reused as a full one.", path)
            return None
        if isinstance(recorded, dict) and recorded.get("key") == key["key"]:
            self.logger.info("Reusing the verdict of %s recorded at %s.", ticket, recorded.get("at"))
            return recorded
        return None

    def push_verdict(self, ticket: str, key: Dict[str, str], root: Optional[Path] = None) -> Optional[JsonTypes.Object]:
        """Return the last verdict that passed, for a push run, when the ticket's own tree is the one that passed.

        Args:
            ticket (str): The ticket ID.
            key (Dict[str, str]): The key of what the checks judge now.
            root (Optional[Path]): The checkout, ``ROOT`` by default.

        Returns:
            Optional[JsonTypes.Object]: The record whose ``PUSH_PARTS`` equal the key's, or None.

        Notes:
            ``origin/develop``, the base, the tools and the other open tickets may differ: the push run checks the
            merge onto ``develop``, the documents and the conventions again, and CI runs the whole suite on the merge.
        """
        path = self.verified_path(ticket, root)
        if path is None or not path.is_file():
            return None
        try:
            recorded = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            self.logger.debug("%s does not parse: it is not reused.", path)
            return None
        if isinstance(recorded, dict) and recorded.get("selection", SuiteMode.FULL) != SuiteMode.FULL:
            self.logger.warning("%s records a verdict of a selection: no push run reuses it.", path)
            return None
        parts = VerdictKey.PUSH_PARTS
        if isinstance(recorded, dict) and all(key.get(part) and recorded.get(part) == key[part] for part in parts):
            self.logger.info("The ticket's own tree of %s passed at %s.", ticket, recorded.get("at"))
            return recorded
        self.logger.info("%s: its own files or the checks changed since its last verdict that passed.", ticket)
        return None

    def record_verdict(
        self,
        ticket: str,
        key: Dict[str, str],
        verdict: JsonTypes.Object,
        code_checks: List[str],
        root: Optional[Path] = None,
    ) -> None:
        """Record a verdict of the whole suite that passed, with its key and the code checks it ran, for reuse.

        Args:
            ticket (str): The ticket ID.
            key (Dict[str, str]): The key of what the checks judged.
            verdict (JsonTypes.Object): The verdict.
            code_checks (List[str]): The checks of the verdict that judge the code.
            root (Optional[Path]): The checkout, ``ROOT`` by default.
        """
        path = self.verified_path(ticket, root)
        selection = verdict.get("selection")
        mode = selection.get("mode", SuiteMode.FULL) if isinstance(selection, dict) else SuiteMode.FULL
        if mode != SuiteMode.FULL:
            self.logger.info("The verdict of %s judged a selection: it is not recorded for reuse.", ticket)
            return
        if path is None or not key.get("tree"):
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        listed = verdict.get("passed_checks", [])
        passed = [str(name) for name in listed if str(name) in code_checks] if isinstance(listed, list) else []
        record = {
            "key": key["key"],
            "tree": key["tree"],
            **{part: key.get(part, "") for part in VerdictKey.PUSH_PARTS},
            "at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "passed_checks": passed,
            "not_applicable": verdict.get("not_applicable", []),
            "selection": SuiteMode.FULL.value,
        }
        path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
        self.logger.info("Recorded the verdict of %s for the tree %s.", ticket, key["tree"][:12])

    def code_check_names(self, verdict: JsonTypes.Object) -> List[str]:
        """Return the checks of a verdict that judge the code: every check but those of the ticket's documents.

        Args:
            verdict (JsonTypes.Object): The verdict.

        Returns:
            List[str]: The names of the code checks that passed.
        """
        passed = verdict["passed_checks"]
        names = (
            [str(name) for name in passed if str(name) not in self.DOCUMENT_CHECKS] if isinstance(passed, list) else []
        )
        self.logger.debug("%d passed checks judge the code.", len(names))
        return names
