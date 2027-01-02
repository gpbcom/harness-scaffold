"""A check's time cap leaves room for the suite on a loaded machine, and a run ends inside the verifier's call (TKT-6).

On 2026-12-22 T3.11 stopped at Verify with ``pytest tests: timed out after 900 s``: the suite had grown to 30 000 tests
and took up to 787 s on a quiet machine, and with ten tickets running at a load of 17 it ran past the 900 s cap of
``CheckCommands``, though no test hung. On 2026-12-29 the suite took up to 1256 s (T9.67, T9.35), past a third of the
3600 s cap, which could not rise while it was also the only bound on a run: two commands of it filled the verifier's
one Bash call of 7200 s. A run now has its own deadline, and the cap of one command may be more than half of it (L-201).
On 2026-12-30 T9.39's push run took 1610.94 s with six tickets running, past a third of the 4800 s cap: its evidence
was not merged yet, so the run is kept in ``SEEN_RUNS_S`` until it is (L-207). The same day T9.40's suite took
1822.93 s with four tickets running, past a third of the 5400 s cap, and is kept there too (L-208).
On 2027-01-02 T9.76's merged evidence held a suite of 2111.38 s, past a third of the 6000 s cap, and the cap became the
whole 6600 s deadline (L-226).
"""

from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import ClassVar, List, Pattern

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.load.group_runs import GroupRuns


class TestTimeoutRoom:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    LOAD_MARGIN: ClassVar[int] = 3
    CLEANUP_COMMANDS: ClassVar[int] = 2
    TREE_REMOVAL_S: ClassVar[int] = 300
    DURATION: ClassVar[Pattern[str]] = re.compile(r" passed.* in (\d+(?:\.\d+)?)s")
    SEEN_RUNS_S: ClassVar[List[float]] = [1610.94, 1822.93]

    def recorded_suite_durations_s(self) -> List[float]:
        durations: List[float] = list(self.SEEN_RUNS_S)
        for evidence in sorted(self.ROOT.glob("docs/tickets/*/tests-evidences/pytest.txt")):
            durations.extend(float(found) for found in self.DURATION.findall(evidence.read_text(encoding="utf-8")))
        return durations

    def verifier_bash_timeout_s(self) -> int:
        settings = json.loads((self.ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        return int(settings["env"]["BASH_MAX_TIMEOUT_MS"]) // 1000

    def test_the_cap_holds_the_longest_recorded_suite_run_with_room_for_load(self) -> None:
        durations = self.recorded_suite_durations_s()
        assert durations, "no pytest evidence with a duration was found under docs/tickets/"
        longest = max(durations)
        assert self.LOAD_MARGIN * longest <= CheckCommands.TIMEOUT_S, (
            f"TIMEOUT_S is {CheckCommands.TIMEOUT_S} s, under {self.LOAD_MARGIN} times the longest run, {longest} s"
        )

    def test_one_capped_command_fits_inside_the_run_s_deadline(self) -> None:
        assert CheckCommands.TIMEOUT_S <= CheckCommands.DEADLINE_S

    def test_the_run_s_deadline_and_its_cleanup_fit_in_the_verifier_s_bash_call(self) -> None:
        cut_command_s = 2 * GroupRuns.GRACE_S
        cleanup_s = self.CLEANUP_COMMANDS * CheckCommands.CLEANUP_TIMEOUT_S
        needed_s = CheckCommands.DEADLINE_S + cut_command_s + cleanup_s + self.TREE_REMOVAL_S
        assert needed_s <= self.verifier_bash_timeout_s(), (
            f"a run may take {needed_s} s, past the verifier's Bash call of {self.verifier_bash_timeout_s()} s"
        )
