from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole


class CompletionScreen:
    """The last screen of ``hscaffold init``: the result, the key files, the problems and the next steps (S-F1-05).

    Attributes:
        COMMAND (ClassVar[str]): The command that shows the screen.
        CONFIG_FILE (ClassVar[str]): The replay file written at the root of the project.
        MANIFEST_FOLDER (ClassVar[str]): The folder of the manifest of the managed files.
        REPLAY_PURPOSE (ClassVar[str]): What the replay file is for.
        MANIFEST_PURPOSE (ClassVar[str]): What the manifest folder is for.
        COMMIT_STEP (ClassVar[str]): The commit advice, which the tool never runs.
        COMMIT_PURPOSE (ClassVar[str]): What the commit advice means.
        CREDENTIALS_STEP (ClassVar[str]): The step that sets the credentials.
        DOCTOR_STEP (ClassVar[str]): The command that checks the installation.
        DOCTOR_PURPOSE (ClassVar[str]): What the check command is for.
        console (TerminalConsole): The writer of the screen.
        logger (Logger): The logger of the screen.
    """

    COMMAND: ClassVar[str] = "init"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    MANIFEST_FOLDER: ClassVar[str] = ".hscaffold/"
    REPLAY_PURPOSE: ClassVar[str] = "your answers: replay them with `hscaffold init --config harness.yaml`"
    MANIFEST_PURPOSE: ClassVar[str] = "the manifest of the managed files"
    COMMIT_STEP: ClassVar[str] = 'git add -A && git commit -m "Set up the harness"'
    COMMIT_PURPOSE: ClassVar[str] = "the first commit is yours"
    CREDENTIALS_STEP: ClassVar[str] = "Set the credentials your adapters need: see the manual, Credentials."
    DOCTOR_STEP: ClassVar[str] = "hscaffold doctor"
    DOCTOR_PURPOSE: ClassVar[str] = "check the installation at any time"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (TerminalConsole): The writer of the screen.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _result_line(self, written: int, seconds: float, skipped: int, healthy: bool) -> str:
        """Build the result line.

        Args:
            written (int): The number of files written.
            seconds (float): The duration of the setup, in seconds.
            skipped (int): The number of steps skipped.
            healthy (bool): Whether the check found no problem.

        Returns:
            str: The result line.
        """
        noun = "step" if skipped == 1 else "steps"
        verdict = "healthy" if healthy else "with problems"
        self.logger.debug("Built the result line for %d skipped %s.", skipped, noun)
        return f"{written} files written in {seconds:.1f} s, {skipped} {noun} skipped. `hscaffold doctor`: {verdict}."

    def _next_steps(self, project_root: Path, commands: Sequence[Tuple[str, str]]) -> List[Tuple[str, str]]:
        """List the next steps, in order.

        Args:
            project_root (Path): The root of the new project.
            commands (Sequence[Tuple[str, str]]): The commands of the chosen toolchains, with their purposes.

        Returns:
            List[Tuple[str, str]]: Each step with its purpose, empty when it has none.
        """
        self.logger.debug("Listing the next steps after %d commands.", len(commands))
        return [
            (f"cd {project_root}", ""),
            *commands,
            (self.COMMIT_STEP, self.COMMIT_PURPOSE),
            (self.CREDENTIALS_STEP, ""),
            (self.DOCTOR_STEP, self.DOCTOR_PURPOSE),
        ]

    ############################
    # Publicly Exposed Methods #
    ############################

    def show(
        self,
        project: str,
        project_root: Path,
        written: int,
        seconds: float,
        skipped: Sequence[Tuple[str, str]],
        files: Sequence[Tuple[str, str]],
        commands: Sequence[Tuple[str, str]],
        problems: Sequence[Tuple[str, str]],
    ) -> ExitCode:
        """Print the done screen.

        Args:
            project (str): The name of the project.
            project_root (Path): The root of the new project.
            written (int): The number of files written.
            seconds (float): The duration of the setup, in seconds.
            skipped (Sequence[Tuple[str, str]]): The title and the reason of each step skipped.
            files (Sequence[Tuple[str, str]]): The names and the purpose of each key file.
            commands (Sequence[Tuple[str, str]]): The command and the purpose of each next step of the toolchains.
            problems (Sequence[Tuple[str, str]]): The problems with their fixes, a fix being empty when there is none.

        Returns:
            ExitCode: ``SUCCESS`` when there is no problem, else ``FAILURE``.
        """
        healthy = not problems
        title = f"Setup finished: {project}" if healthy else f"Setup finished with problems: {project}"
        self.console.header(self.COMMAND, "Done and next steps")
        self.console.line(LineKind.DONE if healthy else LineKind.FAILED, title)
        self.console.write(self._result_line(written, seconds, len(skipped), healthy))
        self.console.text("Files", ThemeRole.ACCENT)
        rows = [(self.CONFIG_FILE, self.REPLAY_PURPOSE), (self.MANIFEST_FOLDER, self.MANIFEST_PURPOSE), *files]
        self.console.table(rows, ("File", "What it is for"))
        if skipped:
            self.console.text("Skipped", ThemeRole.ACCENT)
            for step, reason in skipped:
                self.console.line(LineKind.SKIPPED, f"{step}: {reason}.")
        if problems:
            self.console.text("Problems", ThemeRole.ACCENT)
            for problem, fix in problems:
                self.console.line(LineKind.FAILED, problem)
                if fix:
                    self.console.line(LineKind.NEXT_STEP, fix)
        self.console.text("Next steps", ThemeRole.ACCENT)
        for number, (step, purpose) in enumerate(self._next_steps(project_root, commands), start=1):
            self.console.write(f"{number}. {step}: {purpose}" if purpose else f"{number}. {step}")
        self.logger.info(
            "Showed the done screen of %s with %d skipped steps and %d problems.", project, len(skipped), len(problems)
        )
        return ExitCode.SUCCESS if healthy else ExitCode.FAILURE
