from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.prompt.text import TextPrompt
from hscaffold.engine.managed.generation.scan.exception import SEScanPatternFileUnparsable, SEScanPatternFileUnreadable
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanAnswer
from hscaffold.model.engine.managed.safety.scan.finding.finding import SafetyScanFinding
from hscaffold.model.engine.managed.safety.scan.pattern.exception import SEInvalidSafetyScanPatternException
from hscaffold.model.engine.managed.safety.scan.pattern.pattern import SafetyScanPattern
from hscaffold.model.engine.managed.safety.scan.question.question import SafetyScanQuestion


class SafetyScan(TerminalView[SafetyScanQuestion]):
    """The scan of skills, hooks and settings files for what looks risky, and the questions it asks about each finding.

    Attributes:
        SCANNED_KINDS (ClassVar[Tuple[ManagedFileKind, ...]]): The kinds of managed file a batch scan reads.
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the catalogue of patterns.
        KEY (ClassVar[str]): The only top-level key of the catalogue.
        ANSWER_FROM (ClassVar[str]): Where the answers come from, as the prompts word it.
        QUESTION (ClassVar[str]): The question of a prompt.
        CONFIRM (ClassVar[str]): The question that confirms the files left out.
        LABELS (ClassVar[Dict[SafetyScanAnswer, str]]): The label of each option in a question.
        SHORT_LABELS (ClassVar[Dict[SafetyScanAnswer, str]]): The label of each option in a warning line.
        console (TerminalConsole): The console that writes and reads.
        text_file (TextFile): The reader of a catalogue file given by path.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        patterns (List[SafetyScanPattern]): The patterns looked for, in order.
        logger (Logger): The logger of the scan.

    Notes:
        - **Hooks of Claude Code and Gemini live in settings files** (kinds ``PERMISSIONS`` and ``CI``), so those
          are scanned with the skills and the hook files.
        - **The scan only reads the text it is given**: it never runs it, opens no file of the batch and starts no
          process.
        - **No line's content is ever logged, printed or returned**, only the fields of the finding (NFR-SEC-02).
        - **A finding never refuses a write**: without a terminal the batch is returned unchanged.
        - **A file is left out only after a confirmation that defaults to No** (BR-F3-08, D49).
        - **A typed answer is never logged nor kept.**
    """

    SCANNED_KINDS: ClassVar[Tuple[ManagedFileKind, ...]] = (
        ManagedFileKind.CI,
        ManagedFileKind.HOOK,
        ManagedFileKind.PERMISSIONS,
        ManagedFileKind.SKILL,
    )
    SECTION: ClassVar[str] = "scan-patterns"
    KEY: ClassVar[str] = "patterns"
    ANSWER_FROM: ClassVar[str] = "a terminal"
    QUESTION: ClassVar[str] = "Your answer"
    CONFIRM: ClassVar[str] = "Leave these files out of the write?"
    LABELS: ClassVar[Dict[SafetyScanAnswer, str]] = {
        SafetyScanAnswer.SKIP: "Leave the file out of this write",
        SafetyScanAnswer.WRITE: "Write it as it is",
        SafetyScanAnswer.OTHER: "Another answer (type it)",
    }
    SHORT_LABELS: ClassVar[Dict[SafetyScanAnswer, str]] = {
        SafetyScanAnswer.SKIP: "leave the file out",
        SafetyScanAnswer.WRITE: "write it as it is",
        SafetyScanAnswer.OTHER: "another answer",
    }

    def __init__(
        self,
        console: Optional[TerminalConsole] = None,
        patterns: Optional[Sequence[SafetyScanPattern]] = None,
        text_file: Optional[TextFile] = None,
        app_config: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the scan.

        Args:
            console (Optional[TerminalConsole]): The console to use, a new one by default.
            patterns (Optional[Sequence[SafetyScanPattern]]): The patterns to look for, the packaged catalogue by
                default.
            text_file (Optional[TextFile]): The reader of a catalogue file, a new one by default.
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)
        self.text_file = text_file if text_file else TextFile()
        self.app_config = app_config if app_config else AppConfigFile()
        self.patterns: List[SafetyScanPattern] = list(patterns) if patterns is not None else self.read_patterns()

    ############################
    # Internal Helpers Methods #
    ############################

    def _unparsable(self, path: Path, problem: str) -> SEScanPatternFileUnparsable:
        """Build the error of a file that is no catalogue.

        Args:
            path (Path): The file read.
            problem (str): What is wrong with it, as a sentence.

        Returns:
            SEScanPatternFileUnparsable: The error to raise.
        """
        return SEScanPatternFileUnparsable(
            f"The scan patterns of {path} are unparsable: {problem}",
            "Write a patterns list of name, kind, pattern and what, with each name once.",
        )

    def _parse(self, path: Path, text: str) -> JsonValue:
        """Parse the text of a catalogue file.

        Args:
            path (Path): The file read.
            text (str): Its text.

        Returns:
            JsonValue: The parsed document.

        Raises:
            SEScanPatternFileUnparsable: If the text is not YAML.
        """
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SEScanPatternFileUnparsable(
                f"The scan patterns of {path} are no YAML.",
                "Fix the file, then run the command again.",
            ) from error
        return data

    def _items(self, path: Path, data: JsonValue) -> List[JsonValue]:
        """Return the list of items under ``patterns`` of a parsed catalogue.

        Args:
            path (Path): The file read.
            data (JsonValue): Its parsed document.

        Returns:
            List[JsonValue]: The items, each a mapping.

        Raises:
            SEScanPatternFileUnparsable: If the document is not a catalogue.
        """
        if not isinstance(data, dict) or set(data) != {self.KEY}:
            self.logger.error("The top level of %s is no mapping of the one key.", path)
            raise self._unparsable(path, f"the top level must be a mapping of the one key {self.KEY}.")
        items = data[self.KEY]
        if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
            self.logger.error("The patterns of %s are no list of mappings.", path)
            raise self._unparsable(path, f"{self.KEY} must be a list of mappings.")
        return items

    def _document(self, path: Optional[Path]) -> Tuple[Path, JsonValue]:
        """Read the document of the catalogue: a file given by path, or the section of ``app.yaml``.

        Args:
            path (Optional[Path]): The file to read, or ``None`` for the section of ``app.yaml``.

        Returns:
            Tuple[Path, JsonValue]: The path read and its parsed document.

        Raises:
            SEScanPatternFileUnreadable: If the file cannot be read.
            SEScanPatternFileUnparsable: If the file is not YAML or the section is missing.
        """
        if path is None:
            path = self.catalogue()
            try:
                return path, self.app_config.section(self.SECTION)
            except SEAppConfigUnreadable as error:
                self.logger.error("Cannot read %s.", path)
                raise SEScanPatternFileUnreadable(
                    f"Cannot read the scan patterns of {path}.",
                    "Check that it is a file in UTF-8 that you may read.",
                ) from error
            except SEAppConfigSectionMissing as error:
                self.logger.error("The section %s is missing from %s.", self.SECTION, path)
                raise self._unparsable(path, f"the section {self.SECTION} is missing.") from error
        try:
            text = self.text_file.read(path)
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read %s.", path)
            raise SEScanPatternFileUnreadable(
                f"Cannot read the scan patterns of {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error
        return path, self._parse(path, text)

    def _build(self, path: Path, item: JsonValue) -> SafetyScanPattern:
        """Build one pattern from its mapping.

        Args:
            path (Path): The file read.
            item (JsonValue): The mapping of the pattern.

        Returns:
            SafetyScanPattern: The pattern.

        Raises:
            SEScanPatternFileUnparsable: If the model refuses the item.
        """
        try:
            return SafetyScanPattern.model_validate(item)
        except (SEInvalidSafetyScanPatternException, ValidationError) as error:
            self.logger.error("A pattern of %s is refused: %s.", path, type(error).__name__)
            raise SEScanPatternFileUnparsable(
                f"A pattern of {path} is refused: {error}",
                "Fix the pattern, then run the command again.",
            ) from error

    def _warn(self, questions: Sequence[SafetyScanQuestion]) -> None:
        """Print every question as a warning line.

        Args:
            questions (Sequence[SafetyScanQuestion]): The questions to print.
        """
        for question in questions:
            self.display_warning(question)
        self.logger.info("Printed %d warnings without a terminal.", len(questions))

    def _ask(self, questions: Sequence[SafetyScanQuestion]) -> Set[str]:
        """Ask every question and collect the paths chosen to be left out.

        Args:
            questions (Sequence[SafetyScanQuestion]): The questions to ask.

        Returns:
            Set[str]: The paths chosen to be left out.
        """
        left_out: Set[str] = set()
        for question in questions:
            path = question.finding.path
            if path in left_out:
                self.logger.debug("Skipped a question about a path already left out.")
                continue
            self.display(question)
            options = [option.value for option in question.options]
            answer = ChoicePrompt(self.console, self.QUESTION, self.ANSWER_FROM, options).ask()
            self.logger.debug("Answered a question about %s with %s.", path, answer)
            if answer == SafetyScanAnswer.SKIP.value:
                left_out.add(path)
            elif answer == SafetyScanAnswer.OTHER.value:
                TextPrompt(self.console, self.QUESTION, self.ANSWER_FROM).ask()
                self.console.line(
                    LineKind.INFORMATION,
                    f"{path} is written as it is: a typed answer changes no file on its own.",
                )
        self.logger.info("Asked %d questions, left out %d files.", len(questions), len(left_out))
        return left_out

    ############################
    # Publicly Exposed Methods #
    ############################

    def catalogue(self) -> Path:
        """Give the place of the packaged catalogue.

        Returns:
            Path: The file ``app.yaml``, whose section ``scan-patterns`` holds the patterns.
        """
        return self.app_config.path

    def read_patterns(self, path: Optional[Path] = None) -> List[SafetyScanPattern]:
        """Read the patterns of a catalogue.

        Args:
            path (Optional[Path]): The file to read, or ``None`` for the section of ``app.yaml``.

        Returns:
            List[SafetyScanPattern]: The patterns, in the order of the file.

        Raises:
            SEScanPatternFileUnreadable: If the file is missing, is a folder, cannot be read or is not UTF-8.
            SEScanPatternFileUnparsable: If the file is no catalogue, a pattern is refused or a name is listed twice.
        """
        path, data = self._document(path)
        self.logger.debug("Reading the scan patterns of %s.", path)
        patterns = [self._build(path, item) for item in self._items(path, data)]
        names: Set[str] = set()
        for pattern in patterns:
            if pattern.name in names:
                self.logger.error("The name %s is listed twice in %s.", pattern.name, path)
                raise self._unparsable(path, f"the name {pattern.name} is listed twice.")
            names.add(pattern.name)
        self.logger.info("Read %d scan patterns from %s.", len(patterns), path)
        return patterns

    def scan(self, path: str, text: str) -> List[SafetyScanFinding]:
        """Scan a text line by line against every pattern.

        Args:
            path (str): The path the text is reported under.
            text (str): The text of the skill or hook.

        Returns:
            List[SafetyScanFinding]: One finding per matching line and pattern, sorted by line then check.
        """
        if text.startswith(TextFile.BYTE_ORDER_MARK):
            text = text[len(TextFile.BYTE_ORDER_MARK) :]
        findings: List[SafetyScanFinding] = []
        for number, line in enumerate(text.splitlines(), start=1):
            for pattern in self.patterns:
                if pattern.matches(line):
                    findings.append(
                        SafetyScanFinding(
                            path=path,
                            line=number,
                            kind=pattern.kind,
                            check=pattern.name,
                            what=pattern.what,
                        )
                    )
        findings.sort(key=lambda finding: (finding.line, finding.check))
        self.logger.debug("Scanned %s: %d findings.", path, len(findings))
        return findings

    def scan_batch(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[SafetyScanFinding]:
        """Scan the skill, hook and settings files of a generation batch.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The files and their bytes.

        Returns:
            List[SafetyScanFinding]: The findings, sorted by path, line then check.
        """
        findings: List[SafetyScanFinding] = []
        for managed, data in files:
            if managed.kind not in self.SCANNED_KINDS:
                self.logger.debug("Skipping %s: not a skill, a hook or a settings file.", managed.path)
                continue
            findings.extend(self.scan(managed.path, data.decode(TextFile.ENCODING, errors="replace")))
        findings.sort(key=lambda finding: (finding.path, finding.line, finding.check))
        self.logger.info("Scanned a batch of %d files: %d findings.", len(files), len(findings))
        return findings

    def display(self, question: SafetyScanQuestion) -> None:
        """Print a finding as the engine's clarification question.

        Args:
            question (SafetyScanQuestion): The question to print.
        """
        finding = question.finding
        self.console.text(f"Clarification (scan) in {finding.path}, line {finding.line}")
        self.console.text(f"{finding.what}.")
        for number, option in enumerate(question.options, start=1):
            prefix = "(Recommended) " if number == 1 else ""
            self.console.text(f"  {number}. {prefix}{self.LABELS[option]}")
        self.logger.info("Printed a question for %s.", finding.location)

    def display_warning(self, question: SafetyScanQuestion) -> None:
        """Print a finding as one warning line, for a run with no terminal.

        Args:
            question (SafetyScanQuestion): The question to print as a warning.
        """
        finding = question.finding
        first = self.SHORT_LABELS[question.options[0]]
        others = ", ".join(self.SHORT_LABELS[option] for option in question.options[1:])
        self.console.line(
            LineKind.WARNING,
            f"clarification (scan) {finding.location} {finding.what}. Options: {first} (recommended), {others}.",
        )
        self.logger.info("Printed a warning for %s.", finding.location)

    def questions(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[SafetyScanQuestion]:
        """Turn each finding of the batch into a question.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch to scan.

        Returns:
            List[SafetyScanQuestion]: One question per finding, in the order of the scan.
        """
        return [SafetyScanQuestion(finding=finding) for finding in self.scan_batch(files)]

    def review(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]:
        """Ask about each finding and return the batch to write.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch about to be written.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The batch to write, without the files the person left out.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer (raised by the prompts).
        """
        questions = self.questions(files)
        if not questions:
            self.logger.debug("No finding: the batch is written as it is.")
            return list(files)
        if not self.console.probe.is_interactive():
            self._warn(questions)
            return list(files)
        left_out = self._ask(questions)
        if not left_out:
            return list(files)
        self.console.line(LineKind.INFORMATION, f"Left out of this write: {', '.join(sorted(left_out))}.")
        if ConfirmPrompt(self.console, self.CONFIRM, self.ANSWER_FROM, default=False).ask() == ConfirmAnswer.YES:
            self.logger.info("Left out %d files after confirmation.", len(left_out))
            return [item for item in files if item[0].path not in left_out]
        self.console.line(LineKind.INFORMATION, "Nothing left out: every file is written as it is.")
        self.logger.info("The person kept every file.")
        return list(files)
