from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.checks.weakening_finder import WeakeningFinder
from bootstrap_harness.verification.models.exceptions import SEVerificationError
from bootstrap_harness.verification.models.verification_role import VerificationRole
from bootstrap_harness.verification.models.verification_state import VerificationState
from bootstrap_harness.verification.records.verification_records import VerificationRecords
from bootstrap_harness.verification.storage.verification_git import VerificationGit
from bootstrap_harness.verification.storage.verification_store import VerificationStore


class EditGuard:
    """The refusal of any edit of the checkout since the candidate commit (BR-F25-27).

    Attributes:
        git (VerificationGit): Asks git.
        store (VerificationStore): The verification records.
        records (VerificationRecords): The lifecycle of a record.
        weakening (WeakeningFinder): Finds the tests an edit weakens.
        logger (Logger): Logger instance.

    Notes:
        **An edit voids the checks of a Running or Checked record**: its checks, signals and findings are dropped.
    """

    def __init__(
        self,
        git: Optional[VerificationGit] = None,
        store: Optional[VerificationStore] = None,
        records: Optional[VerificationRecords] = None,
        weakening: Optional[WeakeningFinder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the guard.

        Args:
            git (Optional[VerificationGit]): Asks git. Defaults to a new one.
            store (Optional[VerificationStore]): The records. Defaults to a new one.
            records (Optional[VerificationRecords]): The lifecycle. Defaults to a new one.
            weakening (Optional[WeakeningFinder]): Finds weakened tests. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else VerificationGit()
        self.store = store if store else VerificationStore(self.git)
        self.records = records if records else VerificationRecords()
        self.weakening = weakening if weakening else WeakeningFinder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def guard_record(self, top: Path, record: JsonTypes.Object) -> Optional[JsonTypes.Object]:
        """Refuse any edit of the checkout since the candidate commit, record it and void the checks.

        Args:
            top (Path): The checkout.
            record (JsonTypes.Object): The record.

        Returns:
            Optional[JsonTypes.Object]: The refused edit as stored (``files``, ``weakenings``, ``at``), or ``None``
                when the checkout is clean.
        """
        commit = str(record["candidate_commit"])
        files = sorted(
            set(self.git.lines(top, "diff", "--name-only", "--no-renames", commit))
            | set(self.git.lines(top, "ls-files", "--others", "--exclude-standard"))
        )
        if not files:
            return None
        edit: JsonTypes.Object = {
            "files": files,
            "weakenings": self.weakening.find(top, commit, None),
            "at": self.records.now(),
        }
        record["refused_edits"] = [*self.records.items_of(record, "refused_edits"), edit]
        state = str(record["state"])
        role = VerificationRole.TEST_ENGINEER
        if state in (VerificationState.RUNNING, VerificationState.CHECKED):
            record["checks"] = []
            record["signals"] = []
            record["findings"] = []
            if state == VerificationState.CHECKED:
                self.records.move(
                    record,
                    VerificationState.RUNNING,
                    role,
                    "edit_refused",
                    f"{len(files)} edited files voided the checks.",
                )
            else:
                self.records.add_event(record, role, "edit_refused", f"{len(files)} edited files were refused.")
        else:
            self.records.add_event(record, role, "edit_refused", f"{len(files)} edited files were refused.")
        self.logger.info("Refused %d edited files.", len(files))
        return edit

    def refuse_edit(self, top: Path, record: JsonTypes.Object, edit: JsonTypes.Object) -> SEVerificationError:
        """Save a record whose checkout was edited and return the refusal to raise.

        Args:
            top (Path): The checkout.
            record (JsonTypes.Object): The record.
            edit (JsonTypes.Object): The refused edit.

        Returns:
            SEVerificationError: The refusal.
        """
        self.store.save(top, record)
        files = edit["files"]
        named = ", ".join(map(str, files if isinstance(files, list) else []))
        self.logger.info("The checkout was edited: the refusal is returned.")
        return SEVerificationError(f"The checkout was edited, which is refused: {named}.")
