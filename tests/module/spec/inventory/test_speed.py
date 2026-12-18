from __future__ import annotations

# Standard library imports
from pathlib import Path
from time import perf_counter

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.inventory.inventory import SpecInventory
from tests.module.spec.check.helpers import CheckProject


class TestSpeed:
    FILE_COUNT = 10000
    FILES_PER_FOLDER = 100
    LIMIT_S = 90.0

    def test_ten_thousand_source_files_are_inventoried_in_at_most_90_seconds(self, tmp_path: Path) -> None:
        """Check NFR-PERF-03 with the margin its Measure allows.

        The Proposed budget is 60 seconds for 10,000 source files, and the Measure of the page lets a run reach 50
        percent above it before it is a failure: 90 seconds.
        """
        project = CheckProject(tmp_path)
        for number in range(self.FILE_COUNT):
            folder = project.root / "src" / f"package{number // self.FILES_PER_FOLDER}"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"module{number}.py").write_text(
                f"def function_{number}(value: int) -> int:\n    return value + {number}\n",
                encoding="utf-8",
            )
        flow = SpecInventory(project.roots(), console=TerminalConsole(probe=project.probe))

        started = perf_counter()
        code = flow.inventory()
        elapsed_s = perf_counter() - started

        assert code == ExitCode.SUCCESS
        assert elapsed_s < self.LIMIT_S
