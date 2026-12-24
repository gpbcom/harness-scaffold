from __future__ import annotations

# Standard library imports
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Optional
from xml.etree import ElementTree


class DefectCount:
    """The defects left after the merge: what the hidden acceptance tests of a sample find in its project.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time the tests may run, in seconds.
        REPORT (ClassVar[str]): The name of the JUnit XML report, in the work folder.
        acceptance (Path): The folder of the stored acceptance tests.
        environment (Dict[str, str]): The environment of the tests, ``PYTHONPATH`` left to the count.
    """

    TIMEOUT_S: ClassVar[int] = 600
    REPORT: ClassVar[str] = "report.xml"

    def __init__(self, acceptance: Path, environment: Optional[Dict[str, str]] = None) -> None:
        """Keep the acceptance tests and their environment.

        Args:
            acceptance (Path): The folder of the ``*.py.txt`` files.
            environment (Optional[Dict[str, str]]): The environment, that of this process by default.
        """
        self.acceptance = acceptance
        self.environment = dict(os.environ) if environment is None else environment

    ############################
    # Internal Helpers Methods #
    ############################

    def _copy(self, work: Path) -> List[Path]:
        """Copy the stored files into the work folder, under their Python names.

        Args:
            work (Path): The work folder.

        Returns:
            List[Path]: The copies.
        """
        work.mkdir(parents=True, exist_ok=True)
        copies: List[Path] = []
        for stored in sorted(self.acceptance.glob("*.py.txt")):
            copy = work / stored.name.removesuffix(".txt").replace("-", "_")
            shutil.copyfile(stored, copy)
            copies.append(copy)
        return copies

    def _run(self, project: Path, work: Path) -> None:
        """Run pytest on the work folder, which writes the report.

        Args:
            project (Path): The project under test.
            work (Path): The work folder.

        Notes:
            - A run that times out writes no report, which the count reads as every test failing.
        """
        path = f"{project / 'src'}{os.pathsep}{project}"
        arguments = [sys.executable, "-m", "pytest", str(work), "-q", "-p", "no:cacheprovider"]
        try:
            subprocess.run(
                [*arguments, f"--junitxml={work / self.REPORT}"],
                cwd=work,
                env={**self.environment, "PYTHONPATH": path},
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=False,
                timeout=self.TIMEOUT_S,
            )
        except subprocess.TimeoutExpired:
            (work / self.REPORT).unlink(missing_ok=True)

    def _reported(self, report: Path) -> int:
        """Sum the failures and errors of a report.

        Args:
            report (Path): The JUnit XML report.

        Returns:
            int: The sum over every ``testsuite``.
        """
        suites = ElementTree.parse(report).getroot().iter("testsuite")
        return sum(int(suite.get("failures", "0")) + int(suite.get("errors", "0")) for suite in suites)

    def _written(self, copies: List[Path]) -> int:
        """Count the test functions of the acceptance files.

        Args:
            copies (List[Path]): The files.

        Returns:
            int: The number of ``def test_`` functions and methods.
        """
        pattern = re.compile(r"^\s*(?:async\s+)?def test_", re.MULTILINE)
        return sum(len(pattern.findall(copy.read_text(encoding="utf-8"))) for copy in copies)

    ############################
    # Publicly Exposed Methods #
    ############################

    def count(self, project: Path, work: Path) -> int:
        """Run the acceptance tests on a project and count what fails.

        Args:
            project (Path): The project after the merge step.
            work (Path): The folder the tests are copied to and run in.

        Returns:
            int: The failures and errors of the report, or every test function when no report is written.
        """
        project, work = project.resolve(), work.resolve()
        copies = self._copy(work)
        report = work / self.REPORT
        report.unlink(missing_ok=True)
        self._run(project, work)
        return self._reported(report) if report.is_file() else self._written(copies)
