from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.extension.pack.generic.proposal.source import ProposalSource
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class ScriptProposalSource(ProposalSource):
    """The source that proposes the commands of the ``scripts`` of ``package.json`` and ``composer.json``.

    Attributes:
        SCRIPT_NAMES (ClassVar[Tuple[Tuple[LanguageCommand, Tuple[str, ...]], ...]]): The script names of each
            command, the first present winning.
        LOCKS (ClassVar[Tuple[Tuple[str, str], ...]]): The lock files and the runner each one picks.
        DEFAULT_RUNNER (ClassVar[str]): The runner without a lock file, ``npm``.
        NO_TEST (ClassVar[str]): The text of the placeholder test script of ``npm init``.
        PACKAGE_FILE (ClassVar[str]): ``package.json``.
        COMPOSER_FILE (ClassVar[str]): ``composer.json``.
        logger (Logger): Logger instance.

    Notes:
        - The line of a proposal is that of the script's key.
    """

    PACKAGE_FILE: ClassVar[str] = "package.json"
    COMPOSER_FILE: ClassVar[str] = "composer.json"
    DEFAULT_RUNNER: ClassVar[str] = "npm"
    NO_TEST: ClassVar[str] = "no test specified"
    LOCKS: ClassVar[Tuple[Tuple[str, str], ...]] = (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"))
    SCRIPT_NAMES: ClassVar[Tuple[Tuple[LanguageCommand, Tuple[str, ...]], ...]] = (
        (LanguageCommand.FORMAT, ("format", "fmt")),
        (LanguageCommand.LINT, ("lint",)),
        (LanguageCommand.TYPECHECK, ("typecheck", "type-check", "check-types")),
        (LanguageCommand.TEST, ("test",)),
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the source.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _runner(self, folder: Path) -> str:
        """Pick the runner of the package scripts from the lock files.

        Args:
            folder (Path): The project folder.

        Returns:
            str: ``pnpm`` with a ``pnpm-lock.yaml``, ``yarn`` with a ``yarn.lock``, else ``npm``.
        """
        for lock, runner in self.LOCKS:
            if (folder / lock).is_file():
                self.logger.debug("Picked the runner %s from %s.", runner, lock)
                return runner
        self.logger.debug("Picked the default runner %s.", self.DEFAULT_RUNNER)
        return self.DEFAULT_RUNNER

    def _line(self, text: str, key: str) -> int:
        """Find the line of a script's key, looking after the ``scripts`` key.

        Args:
            text (str): The text of the file.
            key (str): The script name.

        Returns:
            int: The 1-based line of the key, or 1 when it cannot be placed.
        """
        lines = text.splitlines()
        scripts = re.compile(r'"scripts"\s*:')
        pattern = re.compile(r"(?<![^\s{,])" + re.escape(json.dumps(key)) + r"\s*:")
        started = False
        for index, line in enumerate(lines):
            rest = line
            if not started:
                match = scripts.search(line)
                if match is None:
                    continue
                started = True
                rest = line[match.end() :]
            if pattern.search(rest):
                self.logger.debug("Placed a script key on line %d.", index + 1)
                return index + 1
        self.logger.debug("Could not place a script key, line 1 is used.")
        return 1

    def _scripts(self, folder: Path, file: str) -> Optional[Tuple[str, Dict[str, str]]]:
        """Read the ``scripts`` of one file.

        Args:
            folder (Path): The project folder.
            file (str): The file name.

        Returns:
            Optional[Tuple[str, Dict[str, str]]]: The text and the scripts, as text, or ``None`` for no file or a
                file that is not a JSON object.
        """
        text = self._text(folder, file)
        if text is None:
            return None
        try:
            data = json.loads(text)
        except ValueError:
            self.logger.warning("Cannot parse %s: it is not valid JSON.", file)
            return None
        if not isinstance(data, dict):
            self.logger.warning("Cannot use %s: it is not a JSON object.", file)
            return None
        scripts = data.get("scripts")
        found = {str(key): str(value) for key, value in scripts.items()} if isinstance(scripts, dict) else {}
        return text, found

    def _from_file(self, folder: Path, file: str, template: str, install: Optional[str]) -> List[CommandProposal]:
        """Propose the commands of the scripts of one file.

        Args:
            folder (Path): The project folder.
            file (str): The file name.
            template (str): The command line of a script, with ``{script}`` for its name.
            install (Optional[str]): The install command, proposed at line 1, or ``None`` for none.

        Returns:
            List[CommandProposal]: The proposals, in the order of the five names.
        """
        read = self._scripts(folder, file)
        if read is None:
            return []
        text, scripts = read
        proposals: List[CommandProposal] = []
        first = self._proposal(LanguageCommand.INSTALL, install, ".", file, 1) if install else None
        if first is not None:
            proposals.append(first)
        for name, candidates in self.SCRIPT_NAMES:
            script = next((candidate for candidate in candidates if candidate in scripts), None)
            if script is None or (name == LanguageCommand.TEST and self.NO_TEST in scripts[script]):
                continue
            proposal = self._proposal(name, template.format(script=script), ".", file, self._line(text, script))
            if proposal is not None:
                proposals.append(proposal)
        self.logger.debug("Read the scripts of %s, found %d.", file, len(proposals))
        return proposals

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, folder: Path) -> List[CommandProposal]:
        """Find the commands of the scripts of ``package.json``, then of ``composer.json``.

        Args:
            folder (Path): The project folder.

        Returns:
            List[CommandProposal]: The proposals, the install of ``package.json`` first.
        """
        runner = self._runner(folder)
        proposals = self._from_file(folder, self.PACKAGE_FILE, runner + " run {script}", runner + " install")
        proposals.extend(self._from_file(folder, self.COMPOSER_FILE, "composer run-script {script}", None))
        self.logger.info("Found %d commands from package scripts.", len(proposals))
        return proposals
