from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, NoReturn, Optional, Sequence

# First-party imports
from hscaffold.core.file.text.exception import SETextFileError
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import FindingKind, RuleSeverity
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.enforcer.enforcer import RuleEnforcer
from hscaffold.module.rule.exception import SERuleError
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.rule.pack.exception import SERulePackContentInvalidError


class RulePackContent:
    """Reads the rules of a pack, relocates them below a project folder, and proves them on their examples.

    Attributes:
        INDEX (ClassVar[str]): The index of the pack, relative to its root.
        PAGES (ClassVar[str]): The folder of the pages and rule files of the pack, relative to its root.
        MANIFEST (ClassVar[str]): The manifest of the pack, relative to its root.
        REGISTRY (ClassVar[str]): The registry path the proof's report names, no registry being read.
        UNRUNNABLE (ClassVar[str]): The subject of the finding of a rule with no provable enforcer.
        enforcer (RuleEnforcer): Runs the proof of BR-F7-06.
        pages (RulePageFile): Reads the pages and the rule files.
        text (TextFile): Reads the index and the pages.
        logger (Logger): The logger of the class.

    Notes:
        - Nothing is written.
        - **No text of a rule or of a file is logged**, only paths and IDs.
    """

    INDEX: ClassVar[str] = "index.md"
    PAGES: ClassVar[str] = "pages"
    MANIFEST: ClassVar[str] = "hscaffold-pack.yaml"
    REGISTRY: ClassVar[str] = "enforcement.json"
    UNRUNNABLE: ClassVar[str] = "no enforcer runs on the examples"

    def __init__(
        self,
        enforcer: Optional[RuleEnforcer] = None,
        pages: Optional[RulePageFile] = None,
        text: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            enforcer (Optional[RuleEnforcer]): The enforcer that proves the rules, a new one when ``None``.
            pages (Optional[RulePageFile]): The reader of the pages, a new one when ``None``.
            text (Optional[TextFile]): The reader of the files, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else TextFile()
        self.enforcer = enforcer if enforcer else RuleEnforcer(text=self.text)
        self.pages = pages if pages else RulePageFile(self.text)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, cause: str, action: str, error: Optional[BaseException] = None) -> NoReturn:
        """Log an unusable pack and raise its error.

        Args:
            cause (str): The sentence that names what is wrong.
            action (str): The sentence that says what to do.
            error (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SERulePackContentInvalidError: Always.
        """
        self.logger.error("The content of the pack is invalid: %s", cause)
        raise SERulePackContentInvalidError(cause, action) from error

    def _held(self, rule_id: str, path: Optional[str], files: Sequence[str]) -> None:
        """Check that a path a rule names is a file of the pack.

        Args:
            rule_id (str): The rule.
            path (Optional[str]): The path, or ``None`` when there is none to check.
            files (Sequence[str]): The files of the pack.

        Raises:
            SERulePackContentInvalidError: If the pack does not hold the file.
        """
        if path is not None and path not in files:
            self._refuse(f"The rule {rule_id} names {path}, which the pack does not hold.", "Add the file to the pack.")

    def _definition(self, folder: Path, rule_id: str, files: Sequence[str]) -> RuleDefinition:
        """Read and check the rule file of a rule.

        Args:
            folder (Path): The root of the pack.
            rule_id (str): The rule.
            files (Sequence[str]): The files of the pack.

        Returns:
            RuleDefinition: The definition.

        Raises:
            SERulePackContentInvalidError: If the file is absent or invalid, or names a file the pack lacks.
        """
        path = self.pages.definition_path(folder / self.PAGES, rule_id)
        self.logger.debug("Reading the rule file of %s.", rule_id)
        try:
            definition = self.pages.read_definition(path)
        except SERuleError as error:
            self._refuse(f"The rule file of {rule_id} is invalid.", "Fix the rule file.", error)
        if definition is None:
            self._refuse(f"The rule file of {rule_id} is absent.", "Add the rule file to the pack.")
        self._held(rule_id, definition.examples.broken, files)
        self._held(rule_id, definition.examples.clean, files)
        for enforcer in definition.enforcers:
            self._held(rule_id, enforcer.path, files)
        return definition

    def _page(self, folder: Path, rule_id: str) -> str:
        """Read the page of a rule and check its parts.

        Args:
            folder (Path): The root of the pack.
            rule_id (str): The rule.

        Returns:
            str: The Markdown of the page.

        Raises:
            SERulePackContentInvalidError: If the page is absent or lacks a part.
        """
        self.logger.debug("Reading the page of %s.", rule_id)
        try:
            page = self.text.read(self.pages.page_path(folder / self.PAGES, rule_id))
        except SETextFileError as error:
            self._refuse(f"The page of {rule_id} cannot be read.", "Add the page to the pack.", error)
        missing = self.pages.missing_parts(page)
        if missing:
            self._refuse(f"The page of {rule_id} lacks its {', '.join(missing)} part.", "Write the whole page.")
        return page

    def _relocated(self, enforcer: Enforcer, pattern: Optional[re.Pattern[str]], prefix: str) -> Enforcer:
        """Give an enforcer the paths it has below the prefix.

        Args:
            enforcer (Enforcer): The enforcer.
            pattern (Optional[re.Pattern[str]]): Matches a file of the payload as a whole word, ``None`` for none.
            prefix (str): The project-relative folder.

        Returns:
            Enforcer: A copy with its path and its command line relocated.
        """
        path = f"{prefix}/{enforcer.path}" if enforcer.path is not None else None
        command = enforcer.command
        if command is not None and pattern is not None:
            replacement = prefix.replace("\\", "\\\\") + r"/\g<path>"
            command = command.model_copy(update={"line": pattern.sub(replacement, command.line)})
        self.logger.debug("Relocated an enforcer below %s.", prefix)
        return enforcer.model_copy(update={"path": path, "command": command})

    def _report(self, rules: Sequence[RulePackRule]) -> RuleReport:
        """Build the report the proof starts from.

        Args:
            rules (Sequence[RulePackRule]): The rules to prove.

        Returns:
            RuleReport: A report holding their entries and definitions.
        """
        return RuleReport(
            entries=[rule.entry for rule in rules],
            registry_path=self.REGISTRY,
            definitions=[rule.definition for rule in rules],
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def payload(self, files: Sequence[str]) -> List[str]:
        """List the files of a pack that a project receives.

        Args:
            files (Sequence[str]): The files of the pack, as POSIX paths relative to its root.

        Returns:
            List[str]: The files but the manifest, the index and the pages, sorted.
        """
        kept = [
            name
            for name in files
            if name not in (self.MANIFEST, self.INDEX) and PurePosixPath(name).parts[:1] != (self.PAGES,)
        ]
        self.logger.debug("The payload holds %d of %d files.", len(kept), len(files))
        return sorted(kept)

    def read(self, folder: Path, files: Sequence[str]) -> List[RulePackRule]:
        """Read the rules of a pack.

        Args:
            folder (Path): The root of the pack.
            files (Sequence[str]): The files of the pack, as POSIX paths relative to its root.

        Returns:
            List[RulePackRule]: One rule per entry of the index, in its order.

        Raises:
            SERulePackContentInvalidError: If the index is absent, malformed or empty, an entry is retired, a page
                or a rule file is absent or invalid, or an example or an enforcer path is not in ``files``.
        """
        if self.INDEX not in files:
            self._refuse(f"The pack holds no {self.INDEX}.", "Add the index of the rules.")
        index = RuleIndexFile(folder, text=self.text, pages=self.pages)
        try:
            entries = index.entries(folder / self.INDEX)
        except (SERuleError, SETextFileError) as error:
            self._refuse(f"The {self.INDEX} of the pack cannot be read.", "Fix the index.", error)
        if not entries:
            self._refuse(f"The {self.INDEX} of the pack holds no rule.", "Add the rules to the index.")
        rules: List[RulePackRule] = []
        for entry in entries:
            if entry.retired:
                self._refuse(f"The rule {entry.id} of the pack is retired.", "Remove it from the pack.")
            page = self._page(folder, entry.id)
            definition = self._definition(folder, entry.id, files)
            rules.append(RulePackRule(entry=entry, page=page, definition=definition))
        self.logger.info("Read %d rules of the pack.", len(rules))
        return rules

    def located(
        self, rule: RulePackRule, payload: Sequence[str], prefix: str, severity: Optional[RuleSeverity] = None
    ) -> RulePackRule:
        """Relocate a rule below a project folder.

        Args:
            rule (RulePackRule): The rule, which is not changed.
            payload (Sequence[str]): The files the project receives.
            prefix (str): The project-relative POSIX folder they go below.
            severity (Optional[RuleSeverity]): The severity that replaces the rule's, when given.

        Returns:
            RulePackRule: A copy whose examples, enforcer paths and command lines name the files below ``prefix``.

        Notes:
            - A path is replaced in a command line only as a whole word: no letter, digit, ``_``, ``.``, ``/`` or
              ``-`` touches it, but for one leading ``./``.
        """
        definition = rule.definition
        pattern: Optional[re.Pattern[str]] = None
        if payload:
            names = "|".join(re.escape(name) for name in sorted(payload, key=len, reverse=True))
            pattern = re.compile(rf"(?<![\w./-])(?:\./)?(?P<path>{names})(?![\w./-])")
        examples = definition.examples.model_copy(
            update={
                "broken": f"{prefix}/{definition.examples.broken}",
                "clean": f"{prefix}/{definition.examples.clean}",
            }
        )
        enforcers = [self._relocated(enforcer, pattern, prefix) for enforcer in definition.enforcers]
        changed = definition.model_copy(update={"examples": examples, "enforcers": enforcers})
        if severity is not None:
            changed = changed.model_copy(update={"severity": severity})
        self.logger.debug("Located the rule %s below %s.", rule.id, prefix)
        return rule.model_copy(update={"definition": changed})

    async def unproved(self, root: Path, rules: Sequence[RulePackRule]) -> List[RuleFinding]:
        """Prove the located rules on their examples.

        Args:
            root (Path): The root of the project, where the tools run.
            rules (Sequence[RulePackRule]): The located rules.

        Returns:
            List[RuleFinding]: The findings of the proof, then one ``ENFORCER_UNRUNNABLE`` finding for each rule with
                no provable enforcer. Empty when every rule proves itself.
        """
        settings = RulesConfig()
        provable = [rule for rule in rules if rule.definition.provable_enforcers]
        report = await self.enforcer.prove(root, settings, self._report(provable))
        findings = list(report.findings)
        for rule in rules:
            if rule not in provable:
                findings.append(
                    RuleFinding(
                        kind=FindingKind.ENFORCER_UNRUNNABLE,
                        rule_id=rule.id,
                        subject=self.UNRUNNABLE,
                        file=f"{settings.pages_dir}/{rule.id}.yaml",
                    )
                )
        self.logger.info("%d of %d rules do not prove themselves.", len(findings), len(rules))
        return findings
