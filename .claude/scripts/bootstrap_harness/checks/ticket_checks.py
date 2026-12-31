from __future__ import annotations

# Standard library imports
import re
import time
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.failures.environment_failures import EnvironmentFailures
from bootstrap_harness.checks.failures.failing_files import FailingFiles
from bootstrap_harness.checks.models.check_entry import CheckEntry
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.checks.models.suite_selection import SuiteSelection


class TicketChecks:
    """The checks of one ticket, run one after another, with their evidence and their verdict.

    Attributes:
        DETAIL_LINES (int): How many of the last output lines a failure keeps.
        DETAIL_MAX (int): The most characters of a failure's detail.
        PYTEST (str): The start of the name of each check that runs pytest.
        SLUG (re.Pattern[str]): The characters of a check's name that its evidence file's name leaves out.
        ticket (str): The ticket ID.
        root (Path): The tree the checks run in: the clean tree, or the main checkout.
        changed (List[str]): The files the ticket changed, to which a failure is routed.
        runner (CheckCommands): Runs the commands of the checks.
        environment (EnvironmentFailures): Tells a failure of the environment from one of the code.
        routing (FailingFiles): Routes a failure to the files it names.
        repository (Path): The repository of the checks, whose ``docs/tickets/<ID>/`` holds the evidence.
        evidence (Path): The ticket's ``tests-evidences/`` folder.
        failures (List[Dict[str, Union[str, bool]]]): Each failure, with its check, its file and its detail.
        not_applicable (List[str]): Each check that does not apply, with its reason.
        passed (List[str]): The names of the checks that passed.
        entries (List[CheckEntry]): One entry per recorded check, in order.
        outputs (Dict[str, Tuple[str, str]]): Each check's command, as its evidence shows it, and its evidence path.
        selection (Optional[SuiteSelection]): The tests a selected round runs, None for the whole suite (TKT-6).
        times (Dict[str, Tuple[float, float]]): When the command of each check not judged yet started and ended.
        logger (Logger): Logger instance.
    """

    DETAIL_LINES: ClassVar[int] = 12
    DETAIL_MAX: ClassVar[int] = 1500
    PYTEST: ClassVar[str] = "pytest"
    SLUG: ClassVar[re.Pattern[str]] = re.compile(r"[^a-z0-9]+")

    def __init__(
        self,
        ticket: str,
        root: Optional[Path] = None,
        changed: Optional[List[str]] = None,
        runner: Optional[CheckCommands] = None,
        repository: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checks of a ticket, and its evidence folder.

        Args:
            ticket (str): The ticket ID.
            root (Optional[Path]): The tree the checks run in, the repository by default.
            changed (Optional[List[str]]): The files the ticket changed.
            runner (Optional[CheckCommands]): Runs the commands. Defaults to a new one.
            repository (Optional[Path]): The repository of the checks. Defaults to the one of this package.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository is not None else CheckRepository.ROOT
        self.ticket = ticket
        self.root = root if root is not None else self.repository
        self.changed = changed or []
        self.runner = runner if runner else CheckCommands()
        self.environment = EnvironmentFailures(self.repository)
        self.routing = FailingFiles()
        self.evidence = self.repository / "docs" / "tickets" / ticket / "tests-evidences"
        self.evidence.mkdir(parents=True, exist_ok=True)
        self.failures: List[Dict[str, Union[str, bool]]] = []
        self.not_applicable: List[str] = []
        self.passed: List[str] = []
        self.entries: List[CheckEntry] = []
        self.outputs: Dict[str, Tuple[str, str]] = {}
        self.selection: Optional[SuiteSelection] = None
        self.times: Dict[str, Tuple[float, float]] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _decide(self, name: str, code: int, out: str, file: str, route: bool, blame_environment: bool) -> bool:
        """Decide the verdict of a check, and add its failures.

        Args:
            name (str): The check.
            code (int): Its exit code.
            out (str): The output its failure is read from.
            file (str): The file a failure goes to when its output names none of the ticket's.
            route (bool): Whether a failure goes to the ticket's files its output names.
            blame_environment (bool): Whether the caller already knows that a failure is the environment's fault.

        Returns:
            bool: True when it passed.
        """
        if code == 0:
            self.logger.debug("The check %s passed.", name)
            self.passed.append(name)
            return True
        detail = "\n".join(out.splitlines()[-self.DETAIL_LINES :])
        if blame_environment or self.environment.environment_failure(code, out, self.root):
            self.logger.info("The check %s failed because of the environment.", name)
            self.failures.append(
                {"check": name, "file": file, "detail": detail[: self.DETAIL_MAX], "environment": True}
            )
            return False
        named = self.routing.failing_files(out, self.changed) if route else []
        if route and not named and name.startswith(self.PYTEST):
            named = self.routing.failing_tests(out, self.root)
        found = [(path, f"{lines}\n...\n{detail}") for path, lines in named] or [(file, detail)]
        for dockerfile in self.routing.image_test_dockerfiles(out, [path for path, _ in found], self.root):
            if dockerfile not in (path for path, _ in found):
                found.append((dockerfile, f"An image test built from this Dockerfile failed.\n{detail}"))
        for path, text in found:
            self.failures.append({"check": name, "file": path, "detail": text[: self.DETAIL_MAX], "environment": False})
        self.logger.info("The check %s failed on %d files.", name, len(found))
        return False

    def _moment(self, at: float) -> str:
        """Return a moment in local time, with its offset, to the second.

        Args:
            at (float): The moment, in seconds since the epoch.

        Returns:
            str: The moment in ISO 8601.
        """
        return datetime.fromtimestamp(at).astimezone().isoformat(timespec="seconds")

    ############################
    # Publicly Exposed Methods #
    ############################

    def save(self, name: str, command: str, context: str, out: str) -> None:
        """Write a check's output to its evidence file, ``tests-evidences/<check>.txt``.

        Args:
            name (str): The check.
            command (str): The command, as the evidence shows it.
            context (str): Where it ran, or who made it.
            out (str): Its output.
        """
        slug = self.SLUG.sub("-", name.lower()).strip("-")
        where = "the ticket's own files only" if self.root != self.repository else "the main checkout"
        (self.evidence / f"{slug}.txt").write_text(f"{command}\n({context}, on {where})\n\n{out}\n", encoding="utf-8")
        self.outputs[name] = (command, f"docs/tickets/{self.ticket}/tests-evidences/{slug}.txt")
        self.logger.debug("Saved the evidence of %s.", name)

    def check(
        self,
        name: str,
        command: List[str],
        file: str,
        cwd: Optional[Path] = None,
        env: Optional[Dict[str, str]] = None,
        route: bool = True,
    ) -> bool:
        """Run one check and record its result.

        Args:
            name (str): The check.
            command (List[str]): Its command.
            file (str): The file a failure goes to when its output names none of the ticket's.
            cwd (Optional[Path]): The folder it runs in, the tree by default.
            env (Optional[Dict[str, str]]): Variables added to its environment.
            route (bool): Whether a failure goes to the ticket's files its output names.

        Returns:
            bool: True when it passed.

        Notes:
            The verdict is ``judge``'s, from the command's exit code and output.
        """
        folder = cwd if cwd else self.root
        began = time.time()
        code, out = self.runner.run(command, folder, env)
        self.times[name] = (began, time.time())
        self.logger.debug("Ran %s with exit code %d.", name, code)
        self.save(name, f"$ {' '.join(command)}", f"cwd {folder.relative_to(self.root) or '.'}", out)
        return self.judge(name, code, out, file, route)

    def judge(
        self, name: str, code: int, out: str, file: str, route: bool = True, blame_environment: bool = False
    ) -> bool:
        """Record the result of a check whose command already ran, and whose evidence is already saved.

        Args:
            name (str): The check.
            code (int): Its exit code.
            out (str): The output its failure is read from.
            file (str): The file a failure goes to when its output names none of the ticket's.
            route (bool): Whether a failure goes to the ticket's files its output names.
            blame_environment (bool): Whether the caller already knows that a failure is the environment's fault.

        Returns:
            bool: True when it passed.

        Notes:
            A failure goes to the ticket's files its output names (``failing_files``), else, for pytest, to the test
            files it names as failing (``failing_tests``), else to ``file``; with ``route`` off, always to ``file``. A
            failed image test also goes to its package's ``Dockerfile``. A failure of the environment (a missing tool or
            module, or tests that ran out of time on an overloaded machine) goes to no file's owner: it is flagged
            ``environment`` for the person (TKT-6).
        """
        start = len(self.failures)
        verdict = self._decide(name, code, out, file, route, blame_environment)
        command, output = self.outputs.get(name, ("", ""))
        ran = self.times.pop(name, None)
        if code == 0:
            status = CheckStatus.PASSED
        elif code == CheckCommands.TIMED_OUT_CODE:
            status = CheckStatus.TIMED_OUT
        else:
            status = CheckStatus.FAILED
        self.entries.append(
            CheckEntry(
                name=name,
                command=command or "",
                exit_code=code,
                status=status,
                output=output or "",
                failures=tuple(self.failures[start:]),
                started=self._moment(ran[0]) if ran else "",
                ended=self._moment(ran[1]) if ran else "",
                duration_s=round(ran[1] - ran[0], 1) if ran else None,
            )
        )
        return verdict

    def record(self, name: str, out: str, problems: List[Tuple[str, str]], whole: bool = False) -> bool:
        """Record a check made in this process, with its evidence: it passes when it found no problem.

        Args:
            name (str): The check.
            out (str): Its report, for the evidence.
            problems (List[Tuple[str, str]]): Each problem, with the file it goes to and its detail.
            whole (bool): Whether each detail is kept whole, because its maker already cut it to a sane length,
                rather than cut to ``DETAIL_MAX`` characters.

        Returns:
            bool: True when it passed.

        Notes:
            The ``onto develop`` check keeps its details whole: they quote the hunks that do not merge, and a detail
            cut short sent its owner half the conflict.
        """
        self.save(name, f"# {name}", "checked by checks.py itself", out)
        start = len(self.failures)
        for path, text in problems:
            detail = text if whole else text[: self.DETAIL_MAX]
            self.failures.append({"check": name, "file": path, "detail": detail, "environment": False})
        self.entries.append(
            CheckEntry(
                name=name,
                command=f"# {name}",
                exit_code=None,
                status=CheckStatus.FAILED if problems else CheckStatus.PASSED,
                output=self.outputs[name][1],
                failures=tuple(self.failures[start:]),
            )
        )
        if not problems:
            self.passed.append(name)
            return True
        self.logger.info("The check %s found %d problems.", name, len(problems))
        return False

    def skip(self, name: str, reason: str) -> None:
        """Record a check that does not apply, with its reason.

        Args:
            name (str): The check.
            reason (str): Why it does not apply.
        """
        self.logger.debug("The check %s does not apply: %s.", name, reason)
        self.not_applicable.append(f"{name}: {reason}")
        self.entries.append(
            CheckEntry(name=name, command="", exit_code=None, status=CheckStatus.SKIPPED, output="", reason=reason)
        )
