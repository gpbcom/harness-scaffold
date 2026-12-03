from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.load.slot_lock import SlotLock


class HeavySlots(SlotLock):
    """The machine-wide queue of the heavy work: at most ``HS_HEAVY_SLOTS`` runs of ``checks.py`` or the hook at once.

    Attributes:
        SUBFOLDER (str): The folder of the slots under the harness's locks.
        WHAT (str): What the lock is called in the messages.
        HELD_ENV (str): The variable a holder sets for its child processes, so that a harness command it runs (a test
            that runs ``checks.py`` or the hook) takes no second slot.
        SLOTS_ENV (str): The variable that sets the number of slots.
        DEFAULT_SLOTS (int): The number of slots when the variable is not set.
        slots (int): The number of slots.
        logger (Logger): Logger instance.

    Notes:
        - **One or two tickets' checks overloaded the machine** (2026-12-01): each ``checks.py`` run made a clean tree
          of about 94,000 files with its own ``.venv``, ran mypy cold and ``pytest tests -n 2``, built images, and each
          SubagentStop hook of up to 8 workers made another clean tree and ran the repository tests too. The load
          reached 100 to 150 on 22 cores, and the 30 GiB of memory and the swap filled up. Every run of ``checks.py``
          that runs the code checks, and every hook run that runs a command, now holds one of these slots for the whole
          of its work; the others wait their turn (TKT-6, TKT-13, TKT-16).
        - The slots are ``<git common dir>/erp/locks/heavy/slot-<n>.lock``. A process that holds one sets ``HELD_ENV``
          to that file for its children, and a harness command started under it takes none, so that a test of
          ``checks.py`` run by ``checks.py`` never waits for its own parent's slot.
        - The end-to-end lock (``E2eLock``) is taken inside a slot, always after it, so the two never wait on each
          other in a circle.
    """

    SUBFOLDER: ClassVar[str] = "heavy"
    WHAT: ClassVar[str] = "heavy-work slot"
    HELD_ENV: ClassVar[str] = "HS_HEAVY_SLOT_HELD"
    SLOTS_ENV: ClassVar[str] = "HS_HEAVY_SLOTS"
    DEFAULT_SLOTS: ClassVar[int] = 2

    def __init__(
        self,
        repository: Optional[CheckRepository] = None,
        folder: Optional[Path] = None,
        slots: Optional[int] = None,
        poll_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the queue.

        Args:
            repository (Optional[CheckRepository]): Finds git's common directory. Defaults to a new one.
            folder (Optional[Path]): The folder of the slots. Defaults to the one of the checkout the work runs for.
            slots (Optional[int]): The number of slots. Defaults to ``HS_HEAVY_SLOTS``, else ``DEFAULT_SLOTS``.
            poll_s (Optional[float]): How long to sleep between two tries. Defaults to ``POLL_S``.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(repository, folder, poll_s, logger if logger else getLogger(__name__))
        self.slots = slots if slots is not None else self._configured_slots()

    ############################
    # Internal Helpers Methods #
    ############################

    def _configured_slots(self) -> int:
        """Return the number of slots ``HS_HEAVY_SLOTS`` sets, or ``DEFAULT_SLOTS`` when it is unset or wrong.

        Returns:
            int: The number of slots, at least 1.
        """
        value = os.environ.get(self.SLOTS_ENV, "").strip()
        if not value:
            return self.DEFAULT_SLOTS
        if value.isdigit() and int(value) >= 1:
            return int(value)
        self.logger.warning(
            "Invalid %s: %r. "  # noqa: E501
            "Must be a whole number of at least 1, so %d slots are used.",
            self.SLOTS_ENV,
            value,
            self.DEFAULT_SLOTS,
        )
        return self.DEFAULT_SLOTS

    def _slot_names(self) -> List[str]:
        """Return the names of the slot files: ``slot-1.lock`` to ``slot-<slots>.lock``.

        Returns:
            List[str]: The names.
        """
        return [f"slot-{number}.lock" for number in range(1, max(self.slots, 1) + 1)]
