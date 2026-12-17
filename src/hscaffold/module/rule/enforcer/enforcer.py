from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.outcome.outcome import EnforcerOutcome
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.module.rule.enforcer.command.factory.factory import EnforcerCommandRunFactory
from hscaffold.module.rule.enforcer.command.reader import CommandOutputReader
from hscaffold.module.rule.exception import SERuleEnforcerRunError


class EnforcerJudge:
    """Runs one enforcer on one file of the project.

    Attributes:
        ENVIRONMENT_VARIABLE (ClassVar[str]): The variable that holds the file a command runs on.
        text (TextFile): Reads the files of the project.
        reader (CommandOutputReader): Reads the files a tool's output names.
        logger (Logger): Logger instance.

    Notes:
        - **Neither a file's text nor a tool's output is written to a log line.**
        - A ``review`` or an ``agent`` enforcer is never run.
    """

    ENVIRONMENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_RULE_FILE"

    def __init__(
        self,
        text: Optional[TextFile] = None,
        reader: Optional[CommandOutputReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judge.

        Args:
            text (Optional[TextFile]): Reader of the files, a new one by default.
            reader (Optional[CommandOutputReader]): Reader of the tools' output, a new one by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.text = text if text else TextFile()
        self.reader = reader if reader else CommandOutputReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, enforcer: Enforcer) -> SERuleEnforcerRunError:
        """Build the error of an enforcer that cannot be run.

        Args:
            enforcer (Enforcer): The enforcer.

        Returns:
            SERuleEnforcerRunError: The error, to raise.
        """
        self.logger.error("The enforcer of kind %s cannot be run on a file.", enforcer.kind.value)
        return SERuleEnforcerRunError(
            f"The enforcer of kind {enforcer.kind.value!r} cannot be run on a file.",
            "Only a pattern, a command, or a test with a command can be run.",
        )

    def _normalise(self, root: Path, name: str) -> str:
        """Turn a path a tool wrote into a project-relative POSIX path.

        Args:
            root (Path): The root of the project.
            name (str): The path as the tool wrote it.

        Returns:
            str: The path with forward slashes, relative to the root when it was below it, and with no leading ``./``.
        """
        path = name.strip().replace("\\", "/")
        if Path(path).is_absolute():
            for base in (root, root.resolve()):
                try:
                    path = Path(path).relative_to(base).as_posix()
                    break
                except ValueError:
                    self.logger.debug("A path of the output is not below %s.", base)
        while path.startswith("./"):
            path = path[2:]
        return path

    def _pattern(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome:
        """Judge a pattern enforcer.

        Args:
            enforcer (Enforcer): A pattern enforcer.
            root (Path): The root of the project.
            relative (str): The file's project-relative path.

        Returns:
            EnforcerOutcome: The outcome.

        Raises:
            SERuleEnforcerRunError: When the enforcer has no pattern or the file cannot be read.
        """
        if enforcer.pattern is None:
            self.logger.error("The enforcer of kind %s has nothing to run.", enforcer.kind.value)
            raise self._refuse(enforcer)
        try:
            text = self.text.read(root / relative)
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read %s to judge the enforcer.", relative)
            raise SERuleEnforcerRunError(
                f"Cannot read {relative}.",
                "Check that the file exists and is UTF-8.",
            ) from error
        failed = enforcer.pattern.flags(relative, text)
        self.logger.debug("The pattern flags %s: %s.", relative, failed)
        return EnforcerOutcome(failed=failed, files=[relative] if failed else [])

    def _named(self, command: EnforcerCommand, output: str, root: Path, relative: str) -> List[str]:
        """Read the files a failing command names.

        Args:
            command (EnforcerCommand): The command.
            output (str): Its standard output.
            root (Path): The root of the project.
            relative (str): The file the command ran on.

        Returns:
            List[str]: The normalised files, or ``[relative]`` for an exit code output.
        """
        match command.output:
            case OutputFormat.EXIT_CODE:
                return [relative]
            case _:
                return [self._normalise(root, name) for name in self.reader.files(output, command)]

    async def _command(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome:
        """Judge a command enforcer, or a test enforcer with a command.

        Args:
            enforcer (Enforcer): The enforcer.
            root (Path): The root of the project.
            relative (str): The file's project-relative path.

        Returns:
            EnforcerOutcome: The outcome.

        Raises:
            SERuleEnforcerRunError: When the command cannot start or its output cannot be read.
        """
        if enforcer.command is None:
            self.logger.error("The enforcer of kind %s has nothing to run.", enforcer.kind.value)
            raise self._refuse(enforcer)
        factory = EnforcerCommandRunFactory(
            enforcer.command.arguments(relative), root, {self.ENVIRONMENT_VARIABLE: relative}
        )
        run = factory.create()
        self.logger.debug("Running the command of an enforcer on %s.", relative)
        await run.execute()
        result = run.result
        if result is None:
            self.logger.error("The enforcer of kind %s has nothing to run.", enforcer.kind.value)
            raise self._refuse(enforcer)
        if result.exit_code == 0:
            return EnforcerOutcome(failed=False, files=[])
        files = self._named(enforcer.command, result.output, root, relative)
        return EnforcerOutcome(failed=True, files=files)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def judge(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome:
        """Run one enforcer on one file.

        Args:
            enforcer (Enforcer): The enforcer to run.
            root (Path): The root of the project.
            relative (str): The file's project-relative POSIX path.

        Returns:
            EnforcerOutcome: Whether the enforcer failed, and the files it named.

        Raises:
            SERuleEnforcerRunError: When the enforcer is not provable, the file cannot be read, the command cannot
                start or its output cannot be read.
        """
        match enforcer.kind:
            case EnforcerKind.PATTERN:
                outcome = self._pattern(enforcer, root, relative)
            case EnforcerKind.COMMAND | EnforcerKind.TEST:
                outcome = await self._command(enforcer, root, relative)
            case _:
                self.logger.error("The enforcer of kind %s has nothing to run.", enforcer.kind.value)
                raise self._refuse(enforcer)
        self.logger.debug(
            "Judged an enforcer of kind %s on %s: failed is %s.", enforcer.kind.value, relative, outcome.failed
        )
        return outcome
