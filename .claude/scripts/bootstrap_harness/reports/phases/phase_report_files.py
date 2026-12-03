from __future__ import annotations

# Standard library imports
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.reports.phases.phase_report_checker import PhaseReportChecker


class PhaseReportFiles:
    """Where the harness-efficiency report of each phase lives, and whether the one there is valid (TKT-30).

    Attributes:
        REPORTS (Path): The folder of the reports, relative to a checkout.
        REPORT_NAME (str): The name of a report, with its phase number to fill in.
        REPORT_FILE (re.Pattern[str]): The name of a report, whatever its phase.
        SKILL (str): The skill that writes a report.
        COLLECT (str): The command that gathers a phase's facts.
        CHECK (str): The command that checks a report.
        checker (PhaseReportChecker): The shape of a report.
        logger (Logger): Logger instance.
    """

    REPORTS: ClassVar[Path] = Path("docs/tickets")
    REPORT_NAME: ClassVar[str] = "HARNESS-EFFICIENCY-P{number}.md"
    REPORT_FILE: ClassVar[re.Pattern[str]] = re.compile(r"^HARNESS-EFFICIENCY-P(\d+)\.md$")
    SKILL: ClassVar[str] = ".claude/skills/harness-efficiency/SKILL.md"
    COLLECT: ClassVar[str] = "python3 .claude/scripts/reports/efficiency.py collect --phase P{number}"
    CHECK: ClassVar[str] = "python3 .claude/scripts/reports/efficiency.py check --phase P{number}"

    def __init__(self, checker: Optional[PhaseReportChecker] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the reports.

        Args:
            checker (Optional[PhaseReportChecker]): The shape of a report.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.checker = checker if checker else PhaseReportChecker()

    ############################
    # Publicly Exposed Methods #
    ############################

    def report_path(self, root: Path, number: int) -> Path:
        """Return the report of phase ``number`` in the checkout ``root``.

        Args:
            root (Path): The checkout.
            number (int): The phase number.

        Returns:
            Path: The path of the report, which may not exist.
        """
        return root / self.REPORTS / self.REPORT_NAME.format(number=number)

    def file_problems(self, root: Path, number: int) -> List[str]:
        """Return the problems of phase ``number``'s report in ``root``, each prefixed with its path.

        Args:
            root (Path): The checkout.
            number (int): The phase number.

        Returns:
            List[str]: The problems, or the one sentence that says the report is missing.
        """
        path = self.report_path(root, number)
        name = path.relative_to(root).as_posix()
        if not path.is_file():
            self.logger.debug("The report of P%d is missing in %s.", number, root)
            return [
                f"{name} is missing: run the harness-efficiency skill ({self.SKILL}): "
                f"{self.COLLECT.format(number=number)}, write the report, "
                f"then {self.CHECK.format(number=number)} prints nothing (TKT-30)."
            ]
        problems = self.checker.report_problems(path.read_text(encoding="utf-8"), number)
        return [f"{name}: {problem}" for problem in problems]

    def present_reports(self, root: Path) -> List[int]:
        """Return the phases that have a report file in ``root``, in order.

        Args:
            root (Path): The checkout.

        Returns:
            List[int]: The phase numbers.
        """
        self.logger.debug("Returning the phases that have a report file in ``root``, in order.")
        folder = root / self.REPORTS
        found = (
            [self.REPORT_FILE.match(path.name) for path in folder.glob("HARNESS-EFFICIENCY-P*.md")]
            if folder.is_dir()
            else []
        )
        return sorted(int(match.group(1)) for match in found if match)

    def committed_text(self, root: Path, ref: str, number: int) -> str:
        """Return phase ``number``'s report as committed on ``ref``, or an empty string when it is not there.

        Args:
            root (Path): The checkout.
            ref (str): The git reference to read.
            number (int): The phase number.

        Returns:
            str: The report.
        """
        name = (self.REPORTS / self.REPORT_NAME.format(number=number)).as_posix()
        try:
            shown = subprocess.run(
                ["git", "-C", str(root), "show", f"{ref}:{name}"], capture_output=True, text=True, check=False
            )
        except OSError:
            self.logger.warning("Git could not be run to read %s on %s.", name, ref)
            return ""
        return shown.stdout if shown.returncode == 0 else ""
