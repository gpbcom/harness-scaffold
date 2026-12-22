"""A check's time cap leaves room for the full suite on a loaded machine (TKT-6).

On 2026-12-22 T3.11 stopped at Verify with ``pytest tests: timed out after 900 s``: the suite had grown to 30 000 tests
and took up to 787 s on a quiet machine, and with ten tickets running at a load of 17 it ran past the 900 s cap of
``CheckCommands``, though no test hung.
"""

from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Pattern

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands


class TestTimeoutRoom:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    LOAD_MARGIN: ClassVar[int] = 3
    VERIFIER_BASH_TIMEOUT_S: ClassVar[int] = 7200
    DURATION: ClassVar[Pattern[str]] = re.compile(r" passed.* in (\d+(?:\.\d+)?)s")

    def recorded_suite_durations_s(self) -> List[float]:
        durations: List[float] = []
        for evidence in sorted(self.ROOT.glob("docs/tickets/*/tests-evidences/pytest.txt")):
            durations.extend(float(found) for found in self.DURATION.findall(evidence.read_text(encoding="utf-8")))
        return durations

    def test_the_cap_holds_the_longest_recorded_suite_run_with_room_for_load(self) -> None:
        durations = self.recorded_suite_durations_s()
        assert durations, "no pytest evidence with a duration was found under docs/tickets/"
        longest = max(durations)
        assert self.LOAD_MARGIN * longest <= CheckCommands.TIMEOUT_S, (
            f"TIMEOUT_S is {CheckCommands.TIMEOUT_S} s, under {self.LOAD_MARGIN} times the longest run, {longest} s"
        )

    def test_two_capped_commands_fit_in_the_verifier_s_bash_call(self) -> None:
        assert 2 * CheckCommands.TIMEOUT_S <= self.VERIFIER_BASH_TIMEOUT_S
