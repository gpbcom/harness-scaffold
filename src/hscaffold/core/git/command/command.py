from __future__ import annotations

# Standard library imports
import asyncio
import os
from asyncio.subprocess import Process
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class GitCommand(AsyncRunnable):
    """One Git invocation of the orchestrator, started as a list of arguments and never through a shell.

    Attributes:
        ACTION (ClassVar[str]): The action every failure suggests.
        FIXED_ENVIRONMENT (ClassVar[Dict[str, str]]): The variables every invocation gets, over the process's and the
            given ones: no prompt, and Git's messages untranslated.
        executable (str): The Git executable to run.
        arguments (List[str]): The arguments given to Git, after ``-c core.quotepath=false``.
        cwd (Path): The folder Git runs in.
        timeout_s (int): The time the invocation may take, in seconds.
        environment (Dict[str, str]): A copy of the extra variables, empty when none were given.
        process (Optional[Process]): The process, ``None`` until ``run()`` starts it.
        exit_code (Optional[int]): The exit code, ``None`` until the process has ended.
        stdout (bytes): The raw standard output, empty until the process has ended.
        stderr (bytes): The raw error output, empty until the process has ended.
        logger (Logger): Logger instance.

    Notes:
        - ``run()`` starts ``<executable> -c core.quotepath=false <arguments>`` with ``GIT_TERMINAL_PROMPT=0`` in its
          environment and no standard input, so Git never prompts.
        - **Git's messages are never translated:** ``LC_ALL=C`` and ``LANGUAGE=C`` are set for every invocation, so its
          ``fatal:`` and ``error:`` lines and the system errors it quotes are the English texts that ``GitProcess``
          and the retry of ``WorktreeFolder`` (``GIT_TRANSIENT_ERRORS``) recognise, whatever the machine's locale.
        - ``LC_ALL=C`` is chosen over ``LC_MESSAGES=C`` because ``LC_ALL`` wins over every other locale variable, the
          one a person may have set included, and the ``C`` locale exists on every system. Git reads and writes file
          names as bytes, so a name with non-ASCII characters keeps its UTF-8 bytes.
        - A non-zero exit code raises nothing: the caller reads ``exit_code``, ``stdout`` and ``stderr``.
        - ``close()`` kills the process if it still runs, as after a timeout, and is safe when it never started.
    """

    ACTION: ClassVar[str] = "Check that Git is installed and that the folder is a repository, then run it again."
    FIXED_ENVIRONMENT: ClassVar[Dict[str, str]] = {"GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "LANGUAGE": "C"}

    def __init__(
        self,
        executable: str,
        arguments: List[str],
        cwd: Path,
        timeout_s: int,
        environment: Optional[Dict[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command, not started yet.

        Args:
            executable (str): The Git executable to run.
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            timeout_s (int): The time the invocation may take, in seconds.
            environment (Optional[Dict[str, str]]): Extra variables for Git, which win over those of the process
                but not over ``FIXED_ENVIRONMENT``. Copied, so a later change by the caller has no effect.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.executable = executable
        self.arguments = list(arguments)
        self.cwd = cwd
        self.timeout_s = timeout_s
        self.environment = dict(environment) if environment else {}
        self.process: Optional[Process] = None
        self.exit_code: Optional[int] = None
        self.stdout = b""
        self.stderr = b""
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _environment(self) -> Dict[str, str]:
        """Return the process environment with the Git prompt turned off and Git's messages untranslated.

        Returns:
            Dict[str, str]: The environment of this process, then the given variables, then ``FIXED_ENVIRONMENT``
            (``GIT_TERMINAL_PROMPT=0``, ``LC_ALL=C`` and ``LANGUAGE=C``), which no given variable can change.
        """
        return {**os.environ, **self.environment, **self.FIXED_ENVIRONMENT}

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def sub_command(self) -> str:
        """Name the Git sub-command of the arguments.

        Returns:
            str: The first argument that is no option, or ``git`` when there is none.
        """
        return next((argument for argument in self.arguments if not argument.startswith("-")), "git")

    async def initialize(self) -> None:
        """Prepare the invocation, which needs nothing acquired before it starts.

        Notes:
            - A missing executable is found by ``run()``, when the process cannot start.
        """
        self.logger.debug("Preparing %s %s in %s.", self.executable, self.sub_command, self.cwd)

    async def run(self) -> None:
        """Start Git, wait for it and keep its exit code and its output.

        Raises:
            SEGitError: If Git is missing, cannot start or times out.
        """
        self.logger.debug(
            "Running %s %s in %s with %d extra variables.",
            self.executable,
            self.sub_command,
            self.cwd,
            len(self.environment),
        )
        try:
            self.process = await asyncio.create_subprocess_exec(
                self.executable,
                "-c",
                "core.quotepath=false",
                *self.arguments,
                cwd=self.cwd,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=self._environment(),
            )
        except OSError as error:
            self.logger.error("Cannot run %s %s (%s).", self.executable, self.sub_command, type(error).__name__)
            raise SEGitError(
                f"Cannot run {self.executable} {self.sub_command} in {self.cwd}.",
                self.ACTION,
            ) from error
        try:
            self.stdout, self.stderr = await asyncio.wait_for(self.process.communicate(), self.timeout_s)
        except TimeoutError as error:
            self.logger.error("Git %s took longer than %d seconds in %s.", self.sub_command, self.timeout_s, self.cwd)
            raise SEGitError(
                f"Git {self.sub_command} took longer than {self.timeout_s} seconds in {self.cwd}.",
                self.ACTION,
            ) from error
        self.exit_code = self.process.returncode
        self.logger.debug("Git %s exited with %s.", self.sub_command, self.exit_code)

    async def close(self) -> None:
        """Kill the process if it still runs, and wait for it."""
        process = self.process
        if process is None or process.returncode is not None:
            return
        self.logger.warning("Killing git %s in %s.", self.sub_command, self.cwd)
        try:
            process.kill()
        except ProcessLookupError:
            self.logger.debug("Git %s had already ended.", self.sub_command)
        await process.wait()
