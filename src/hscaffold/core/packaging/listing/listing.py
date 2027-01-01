from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.packaging.process.process import PackagingProcess


class RegistryListing(PackagingProcess):
    """The child process that prints the registry listing of a tool environment, its two outputs kept apart.

    Attributes:
        interpreter (Path): The Python interpreter of the tool environment.
        script (Path): The script the interpreter runs.
        arguments (List[str]): The interpreter and the script, as the process is started.
        output (str): The decoded standard output, empty until ``run()`` has finished.
        error_output (str): The decoded standard error, empty until ``run()`` has finished.
        exit_code (Optional[int]): The exit code, ``None`` until ``run()`` has finished.
        process (Optional[asyncio.subprocess.Process]): The process, ``None`` until ``run()`` starts it.
        logger (Logger): Logger instance.

    Notes:
        - The process is started with ``asyncio.create_subprocess_exec``, never through a shell.
        - It inherits the environment and the standard input of the engine.
        - One listing is one run: build a new one through ``RegistryListingFactory`` for each run.
        - A non-zero exit code raises nothing: the code and both outputs are kept.
        - **The outputs are never written to a log line.**
        - The caller bounds it with ``asyncio.wait_for(listing.execute(), timeout_s)``.
    """

    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None:
        """Create the listing, not started yet.

        Args:
            interpreter (Path): The Python interpreter of the tool environment.
            script (Path): The script the interpreter runs.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__([str(interpreter), str(script)])
        self.interpreter = interpreter
        self.script = script
        self.logger = logger if logger else getLogger(__name__)
