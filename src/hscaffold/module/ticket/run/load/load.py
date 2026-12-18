from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.module.setup.generation.pack.set import PackSet


class TicketTestLoad:
    """The loading of the tests a test-writer wrote, with the commands of the project's language packs.

    Attributes:
        COMMANDS (ClassVar[Dict[str, Tuple[str, ...]]]): By pack id, the names of the
            toolchain commands that load tests, in order.
        ARGUMENTS (ClassVar[Dict[str, Tuple[str, ...]]]): By pack id, the arguments added to the last
            command, followed by the test files.
        NO_TESTS_CODES (ClassVar[Dict[str, int]]): By pack id, the exit code that means the files
            hold no test.
        TAIL_LINES (ClassVar[int]): The number of last output lines quoted when no error line is found.
        PYTHON_ERROR (ClassVar[Pattern[str]]): A pytest error line whose text is an exception.
        PYTHON_MODULE (ClassVar[Pattern[str]]): The text of a missing module.
        PYTHON_NAME (ClassVar[Pattern[str]]): The text of a name that cannot be imported.
        TYPESCRIPT_ERROR (ClassVar[Pattern[str]]): A compiler error line.
        TYPESCRIPT_MODULE (ClassVar[Pattern[str]]): The text of a missing module.
        TYPESCRIPT_MEMBER (ClassVar[Pattern[str]]): The text of a missing export.
        config (HarnessConfig): The configuration of the project.
        packs (PackSet): The language packs of the configuration.
        skipped (Dict[str, str]): By task id, one sentence saying why its tests were not loaded.
        logger (Logger): Logger instance.

    Notes:
        - The table of ``COMMANDS``, ``ARGUMENTS`` and ``NO_TESTS_CODES`` stands here until the language packs give
          the loading command themselves.
        - The tables are keyed by the ``ID`` of the pack classes, as the engine's code names no language
          (``tests/extension/pack/test_language_name.py``).
        - **The output of a command is never logged**, as it may quote the code of the tests.
        - A pack with no entry, a command that cannot start and a failing ``install`` are no fault of the agent:
          they are skipped with a warning.
    """

    COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        PythonPack.ID: ("test",),
        TypeScriptPack.ID: ("install", "typecheck"),
    }
    ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]] = {PythonPack.ID: ("--collect-only", "-q")}
    NO_TESTS_CODES: ClassVar[Dict[str, int]] = {PythonPack.ID: 5}
    TAIL_LINES: ClassVar[int] = 10
    PYTHON_ERROR: ClassVar[Pattern[str]] = re.compile(r"^E\s+(\w+(?:\.\w+)*(?:Error|Exception))\b:?\s*(.*)$")
    PYTHON_MODULE: ClassVar[Pattern[str]] = re.compile(r"No module named '([^']+)'")
    PYTHON_NAME: ClassVar[Pattern[str]] = re.compile(r"cannot import name '([^']+)' from '([^']+)'")
    TYPESCRIPT_ERROR: ClassVar[Pattern[str]] = re.compile(r"^(.+?)\((\d+),(\d+)\): error (TS\d+): (.*)$")
    TYPESCRIPT_MODULE: ClassVar[Pattern[str]] = re.compile(r"Cannot find module '([^']+)'")
    TYPESCRIPT_MEMBER: ClassVar[Pattern[str]] = re.compile(r"has no exported member '([^']+)'")

    def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None:
        """Create the loader.

        Args:
            config (HarnessConfig): The configuration of the project.
            packs (Optional[PackSet]): The language packs. ``None`` means a default set.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.config = config
        self.packs = packs if packs else PackSet()
        self.skipped: Dict[str, str] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _named(self, name: str, interface: str) -> bool:
        """Say whether a name appears in the interface as a whole word.

        Args:
            name (str): The name.
            interface (str): The interface text.

        Returns:
            bool: ``True`` when the interface names it.
        """
        return re.search(r"(?<![\w.])" + re.escape(name) + r"(?![\w])", interface) is not None

    def _tail(self, output: str) -> str:
        """Quote the last lines of an output.

        Args:
            output (str): The output.

        Returns:
            str: Its last non-empty lines.
        """
        lines = [line for line in output.splitlines() if line.strip()]
        self.logger.debug("Quoting the last lines of an output of %d lines.", len(lines))
        return "\n".join(lines[-self.TAIL_LINES :])

    def _pytest_problem(self, output: str, interface: str) -> str:
        """Judge the output of a failed pytest loading.

        Args:
            output (str): The output.
            interface (str): The interface text.

        Returns:
            str: The unexpected error lines, empty when all are expected, or the last lines with no error line.
        """
        errors = [line.strip() for line in output.splitlines() if self.PYTHON_ERROR.match(line)]
        if not errors:
            return self._tail(output)
        unexpected: List[str] = []
        for line in errors:
            module = self.PYTHON_MODULE.search(line)
            name = self.PYTHON_NAME.search(line)
            if module:
                dotted = module.group(1)
                expected = dotted in interface or dotted.replace(".", "/") in interface
            elif name:
                expected = self._named(name.group(1), interface)
            else:
                expected = False
            if not expected:
                unexpected.append(line)
        self.logger.debug("Found %d unexpected errors of %d.", len(unexpected), len(errors))
        return "\n".join(unexpected)

    def _compiler_problem(self, output: str, files: List[str], interface: str) -> str:
        """Judge the output of a failed typecheck.

        Args:
            output (str): The output.
            files (List[str]): The test files of the task.
            interface (str): The interface text.

        Returns:
            str: The unexpected error lines of the files, empty when all are expected, or the last lines.
        """
        known = {file.removeprefix("./") for file in files}
        errors: List[Tuple[str, str]] = []
        for line in output.splitlines():
            match = self.TYPESCRIPT_ERROR.match(line.strip())
            if match and match.group(1).removeprefix("./") in known:
                errors.append((line.strip(), match.group(5)))
        if not errors and not any(self.TYPESCRIPT_ERROR.match(line.strip()) for line in output.splitlines()):
            return self._tail(output)
        unexpected: List[str] = []
        for line, message in errors:
            module = self.TYPESCRIPT_MODULE.search(message)
            member = self.TYPESCRIPT_MEMBER.search(message)
            if module:
                expected = module.group(1).lstrip("./") in interface
            elif member:
                expected = self._named(member.group(1), interface)
            else:
                expected = False
            if not expected:
                unexpected.append(line)
        self.logger.debug("Found %d unexpected errors of %d.", len(unexpected), len(errors))
        return "\n".join(unexpected)

    def _files(self, folder: Path, task: PlanTask, pack: LanguagePack, owned: str, by_extension: bool) -> List[str]:
        """Pick the files of a task that a pack loads.

        Args:
            folder (Path): The worktree.
            task (PlanTask): The task.
            pack (LanguagePack): The pack.
            owned (str): The folder the pack owns, ``.`` for the root.
            by_extension (bool): Whether the pack's extensions filter the files.

        Returns:
            List[str]: The files, relative to the folder the pack owns.
        """
        extensions = tuple(pack.describe().extensions)
        picked: List[str] = []
        for file in task.files:
            if not (folder / file).is_file():
                continue
            if by_extension and not file.endswith(extensions):
                continue
            if owned == ".":
                picked.append(file)
            elif file.startswith(owned + "/"):
                picked.append(file[len(owned) + 1 :])
        self.logger.debug("Picked %d files of %s for the %s pack.", len(picked), task.id, pack.describe().id)
        return picked

    def _skip(self, task: PlanTask, reason: str) -> str:
        """Record that the tests of a task were not loaded.

        Args:
            task (PlanTask): The task.
            reason (str): One sentence saying why.

        Returns:
            str: An empty text.
        """
        self.logger.warning("Skipped the loading of the tests of %s: %s", task.id, reason)
        previous = self.skipped.get(task.id)
        self.skipped[task.id] = f"{previous} {reason}" if previous else reason
        return ""

    def _argv(self, pack_id: str, command: ToolchainCommand, files: List[str], last: bool) -> List[str]:
        """Build the argument list of one command.

        Args:
            pack_id (str): The id of the pack.
            command (ToolchainCommand): The command.
            files (List[str]): The test files.
            last (bool): Whether it is the last command.

        Returns:
            List[str]: The arguments, with the extra arguments and the files for the last command of a pack that
                has some.
        """
        argv = list(command.arguments)
        self.logger.debug("Building the %s command of the %s pack.", command.name, pack_id)
        if last and pack_id in self.ARGUMENTS:
            argv.extend(self.ARGUMENTS[pack_id])
            argv.extend(files)
        return argv

    async def _load(self, folder: Path, task: PlanTask, pack: LanguagePack, owned: str, files: List[str]) -> str:
        """Run the loading commands of one pack.

        Args:
            folder (Path): The worktree.
            task (PlanTask): The task.
            pack (LanguagePack): The pack.
            owned (str): The folder the pack owns.
            files (List[str]): The files to load, relative to that folder.

        Returns:
            str: The problem, empty when the files load or the loading is skipped.
        """
        pack_id = pack.describe().id
        self.logger.debug("Loading %d files of %s with the %s pack.", len(files), task.id, pack_id)
        available = {command.name: command for command in pack.commands(self.packs.toolchain(self.config, pack))}
        wanted = [available[name] for name in self.COMMANDS[pack_id] if name in available]
        if not wanted or len(wanted) < len(self.COMMANDS[pack_id]):
            return self._skip(task, f"The {pack_id} toolchain has no command to load tests.")
        for position, command in enumerate(wanted):
            last = position == len(wanted) - 1
            argv = self._argv(pack_id, command, files, last)
            code, output = await self._run(argv, folder / owned / command.working_folder)
            if code is None:
                return self._skip(task, f"The {command.name} command of the {pack_id} pack cannot start.")
            if last:
                if code == 0 or code == self.NO_TESTS_CODES.get(pack_id):
                    return ""
                return self.problem(pack_id, output, files, task.interface)
            if code != 0:
                return self._skip(task, f"The {command.name} command of the {pack_id} pack failed.")
        return ""

    async def _run(self, argv: List[str], cwd: Path) -> Tuple[Optional[int], str]:
        """Run one command.

        Args:
            argv (List[str]): The arguments.
            cwd (Path): The folder to run in.

        Returns:
            Tuple[Optional[int], str]: The exit code and the output, ``None`` as the code when it cannot start.
        """
        self.logger.debug("Running a loading command in %s.", cwd)
        command = FixedCommandFactory(argv, cwd).create()
        try:
            await command.execute()
        except SEFixedCommandUnstartable:
            return None, ""
        if command.result is None:
            return None, ""
        return command.result.exit_code, command.result.output

    ############################
    # Publicly Exposed Methods #
    ############################

    def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str:
        """Judge the output of a loading command that failed.

        Args:
            pack_id (str): The id of the pack.
            output (str): The output of the command.
            files (List[str]): The test files of the task.
            interface (str): The interface of the task.

        Returns:
            str: An empty text when the only errors are imports the interface names, else a text that quotes the
                errors, or the last lines of the output when it holds no error line.
        """
        self.logger.debug("Judging a failed loading of the %s pack.", pack_id)
        if pack_id == PythonPack.ID:
            return self._pytest_problem(output, interface)
        if pack_id == TypeScriptPack.ID:
            return self._compiler_problem(output, files, interface)
        return self._tail(output)

    async def check(self, folder: Path, task: PlanTask) -> str:
        """Load the files of a task that exist in a folder, per language pack.

        Args:
            folder (Path): The worktree.
            task (PlanTask): The task.

        Returns:
            str: An empty text when they load, when the only errors are expected or when the loading is skipped,
                else the problem.
        """
        problems: List[str] = []
        for pack in self.packs.packs(self.config):
            pack_id = pack.describe().id
            for owned in self.packs.folders(self.config, pack):
                if pack_id not in self.COMMANDS:
                    if self._files(folder, task, pack, owned, False):
                        self._skip(task, f"The {pack_id} pack has no command to load tests.")
                    continue
                files = self._files(folder, task, pack, owned, True)
                if not files:
                    self.logger.debug("No %s file to load for %s.", pack_id, task.id)
                    continue
                text = await self._load(folder, task, pack, owned, files)
                if text:
                    problems.append(text)
        self.logger.info("Loaded the tests of %s, %d problems.", task.id, len(problems))
        return "\n".join(problems)
