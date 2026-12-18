from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.outcome.outcome import EnforcerOutcome
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.engine.engine import SyntaxTreeEngine
from hscaffold.module.rule.structure.engine.sitter.sitter import TreeSitterEngine
from hscaffold.module.rule.structure.language.language import PackTreeLanguages


class StructureEnforcer:
    """Runs one ``structure`` enforcer on one file.

    Attributes:
        engine (SyntaxTreeEngine): The engine that matches the query, a new ``TreeSitterEngine`` by default.
        text (TextFile): The reader of the query and of the judged file.
        languages (PackTreeLanguages): The tree languages the packs declare.
        logger (Logger): Logger instance.

    Notes:
        - A match of the query is a break of the rule: the query describes the structure that must not appear.
        - The choice of the engine waits for Q15: the class only uses the methods of ``SyntaxTreeEngine``.
        - **The text of a file is never written to a log line.**
    """

    def __init__(
        self,
        engine: Optional[SyntaxTreeEngine] = None,
        text: Optional[TextFile] = None,
        languages: Optional[PackTreeLanguages] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the enforcer.

        Args:
            engine (Optional[SyntaxTreeEngine]): The engine to use, a new ``TreeSitterEngine`` by default.
            text (Optional[TextFile]): The file reader to use, a new ``TextFile`` by default.
            languages (Optional[PackTreeLanguages]): The packs' languages, a new ``PackTreeLanguages`` by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.engine: SyntaxTreeEngine = engine if engine else TreeSitterEngine()
        self.text = text if text else TextFile()
        self.languages = languages if languages else PackTreeLanguages()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, root: Path, relative: str) -> str:
        """Read one file below the root.

        Args:
            root (Path): The folder of the project.
            relative (str): The path of the file, relative to the root.

        Returns:
            str: The text of the file.

        Raises:
            SERuleEnforcerRunError: When the file cannot be read.
        """
        try:
            return self.text.read(root / relative)
        except SETextFileUnreadable as error:
            cause = f"The file {relative} cannot be read."
            self.logger.error("Cannot run the structure enforcer: %s", cause)
            raise SERuleEnforcerRunError(cause, "Check that the file exists and is UTF-8 text.") from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def language(self, relative: str) -> TreeLanguage:
        """Find the language of a file from its suffix, case ignored.

        Args:
            relative (str): The path of the file.

        Returns:
            TreeLanguage: The first language, in the packs' order, whose suffixes hold the suffix of the file.

        Raises:
            SERuleEnforcerRunError: When no language claims the suffix.
        """
        suffix = Path(relative).suffix.lower()
        for language in self.languages.languages():
            if suffix in language.suffixes:
                return language
        cause = f"The file {relative} has a suffix no syntax tree language claims."
        self.logger.error("Cannot run the structure enforcer: %s", cause)
        raise SERuleEnforcerRunError(cause, "Judge only files whose language a language pack declares.")

    def outcome(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome:
        """Run the enforcer on one file.

        Args:
            enforcer (Enforcer): The ``structure`` enforcer, whose path is the query file.
            root (Path): The folder of the project.
            relative (str): The path of the judged file, relative to the root.

        Returns:
            EnforcerOutcome: Failed, naming the file, when the query matches, passed otherwise.

        Raises:
            SERuleEnforcerRunError: When the enforcer has no path, the language is unknown, a file cannot be read or
                the engine refuses the query.
        """
        if not enforcer.path:
            cause = "The structure enforcer has no query file."
            self.logger.error("Cannot run the structure enforcer: %s", cause)
            raise SERuleEnforcerRunError(cause, "Give the path of the query file in the enforcer.")
        language = self.language(relative)
        query = self._read(root, enforcer.path)
        source = self._read(root, relative)
        lines = self.engine.lines(language, query, source)
        self.logger.debug("The query matched %d lines of %s.", len(lines), relative)
        if lines:
            return EnforcerOutcome(failed=True, files=[relative])
        return EnforcerOutcome(failed=False, files=[])
