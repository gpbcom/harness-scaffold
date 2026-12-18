from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional
from urllib.parse import unquote, urlparse

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.outcome.outcome import EnforcerOutcome
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.enforcer.command.factory.factory import EnforcerCommandRunFactory
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.structure import StructureEnforcer


class RuleEnforcer:
    """Runs the enforcers of the rules: one on one file, or each one on the examples of its rule (BR-F7-06).

    Attributes:
        ENVIRONMENT_VARIABLE (ClassVar[str]): The variable that holds the file a command runs on.
        text (TextFile): Reads the files of the project.
        structure (StructureEnforcer): Judges the structure enforcers, on the same text reader.
        logger (Logger): Logger instance.

    Notes:
        - A broken example must fail its enforcer and name itself, and a clean one must pass.
        - A ``review`` or an ``agent`` enforcer is never run (BR-F7-01).
        - **Neither a file's text nor a tool's output is written to a log line.**
    """

    ENVIRONMENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_RULE_FILE"

    def __init__(
        self,
        text: Optional[TextFile] = None,
        structure: Optional[StructureEnforcer] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the enforcer.

        Args:
            text (Optional[TextFile]): Reader of the files, a new one by default.
            structure (Optional[StructureEnforcer]): Judge of the structure enforcers, one on ``text`` by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.text = text if text else TextFile()
        self.structure = structure if structure else StructureEnforcer(text=self.text)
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
            "Only a pattern, a structure query, a command, or a test with a command can be run.",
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

    def _parse_json(self, output: str) -> JsonValue:
        """Parse the output as JSON.

        Args:
            output (str): The standard output of the tool.

        Returns:
            JsonValue: The parsed document.

        Raises:
            SERuleEnforcerRunError: When the output is not valid JSON.
        """
        try:
            return json.loads(output)
        except ValueError as error:
            self.logger.error("The output of the enforcer command is not JSON.")
            raise SERuleEnforcerRunError(
                "The output of the enforcer command is not valid JSON.",
                "Check the output format of the command, or run the tool by hand.",
            ) from error

    def _uri_path(self, uri: str) -> str:
        """Turn a SARIF URI into the path a tool wrote.

        Args:
            uri (str): The URI of an artifact.

        Returns:
            str: The path of a ``file:`` URI, any other URI unchanged.
        """
        self.logger.debug("Reading an artifact URI.")
        parsed = urlparse(uri)
        if parsed.scheme != "file":
            return uri
        path = unquote(parsed.path)
        if re.match(r"^/[A-Za-z]:", path):
            return path[1:]
        return path

    def _member(self, value: JsonValue, key: str) -> JsonValue:
        """Read one key of an object.

        Args:
            value (JsonValue): A parsed value.
            key (str): The key to read.

        Returns:
            JsonValue: The member, or ``None`` when the value is no object or has no such key.
        """
        return value.get(key) if isinstance(value, dict) else None

    def _items(self, value: JsonValue) -> List[JsonValue]:
        """Read an array.

        Args:
            value (JsonValue): A parsed value.

        Returns:
            List[JsonValue]: The items, empty when the value is no array.
        """
        return list(value) if isinstance(value, list) else []

    def _sarif_files(self, document: JsonValue) -> List[str]:
        """Read the artifact URIs of a SARIF document.

        Args:
            document (JsonValue): The parsed SARIF document.

        Returns:
            List[str]: The paths, with duplicates.

        Raises:
            SERuleEnforcerRunError: When the document is not an object.
        """
        if not isinstance(document, dict):
            self.logger.error("The SARIF output is not an object.")
            raise SERuleEnforcerRunError(
                "The SARIF output is not a JSON object.",
                "Check that the command writes a SARIF document.",
            )
        found: List[str] = []
        for run in self._items(document.get("runs")):
            for result in self._items(self._member(run, "results")):
                for location in self._items(self._member(result, "locations")):
                    physical = self._member(location, "physicalLocation")
                    artifact = self._member(physical, "artifactLocation")
                    uri = self._member(artifact, "uri")
                    if isinstance(uri, str):
                        found.append(self._uri_path(uri))
        return found

    def _keyed_files(self, value: JsonValue, key: str) -> List[str]:
        """Collect the string values of a key at any depth.

        Args:
            value (JsonValue): A parsed value.
            key (str): The key that names a file.

        Returns:
            List[str]: The values, with duplicates.
        """
        self.logger.debug("Collecting the values of the key %s.", key)
        found: List[str] = []
        if isinstance(value, dict):
            members: Dict[str, JsonValue] = value
            for name, member in members.items():
                if name == key and isinstance(member, str):
                    found.append(member)
                else:
                    found.extend(self._keyed_files(member, key))
        elif isinstance(value, list):
            for item in value:
                found.extend(self._keyed_files(item, key))
        return found

    def _line_files(self, output: str, pattern: str) -> List[str]:
        """Collect the ``file`` group of each matching line.

        Args:
            output (str): The standard output of the tool.
            pattern (str): The regular expression with a ``file`` group.

        Returns:
            List[str]: The files, with duplicates.
        """
        self.logger.debug("Matching the lines of the output.")
        found: List[str] = []
        for line in output.splitlines():
            match = re.search(pattern, line)
            if match is not None:
                found.append(match.group(EnforcerCommand.FILE_GROUP))
        return found

    def _judge_pattern(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome:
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
                return [self._normalise(root, name) for name in self.output_files(output, command)]

    def _skipped(self, report: RuleReport, entry: RuleEntry, definition: Optional[RuleDefinition]) -> bool:
        """Tell whether a rule is left out of the proof.

        Args:
            report (RuleReport): The report.
            entry (RuleEntry): The rule's entry.
            definition (Optional[RuleDefinition]): The rule file, if read.

        Returns:
            bool: ``True`` for a retired rule, one with no definition, an invalid file or a missing example.
        """
        if entry.retired or definition is None:
            self.logger.debug("The rule %s is retired or has no rule file.", entry.id)
            return True
        examples = (definition.examples.broken, definition.examples.clean)
        for finding in report.findings_of(entry.id):
            if finding.kind is FindingKind.RULE_FILE_INVALID:
                return True
            if finding.kind is FindingKind.PATH_NOT_FOUND and finding.subject in examples:
                return True
        return False

    def _finding(self, kind: FindingKind, rule_id: str, subject: str, rule_file: str) -> RuleFinding:
        """Build one finding and log it.

        Args:
            kind (FindingKind): The kind of gap.
            rule_id (str): The rule.
            subject (str): What the finding names.
            rule_file (str): The rule file.

        Returns:
            RuleFinding: The finding.
        """
        self.logger.warning("The rule %s does not prove itself: %s.", rule_id, kind.value)
        return RuleFinding(kind=kind, rule_id=rule_id, subject=subject, file=rule_file)

    async def _judge_command(self, enforcer: Enforcer, root: Path, relative: str) -> EnforcerOutcome:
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

    async def _prove_enforcer(
        self, enforcer: Enforcer, definition: RuleDefinition, root: Path, rule_file: str
    ) -> List[RuleFinding]:
        """Prove one enforcer on the two examples of its rule.

        Args:
            enforcer (Enforcer): The enforcer.
            definition (RuleDefinition): The rule file.
            root (Path): The root of the project.
            rule_file (str): The rule file's path.

        Returns:
            List[RuleFinding]: The findings, none when the enforcer proves itself.
        """
        self.logger.debug("Proving an enforcer of the rule %s.", definition.id)
        found: List[RuleFinding] = []
        broken = definition.examples.broken
        clean = definition.examples.clean
        try:
            outcome = await self.judge(enforcer, root, broken)
            if not outcome.failed or not outcome.names(broken):
                found.append(self._finding(FindingKind.BROKEN_EXAMPLE_PASSES, definition.id, broken, rule_file))
            outcome = await self.judge(enforcer, root, clean)
            if outcome.failed:
                subject = outcome.files[0] if outcome.files else clean
                found.append(self._finding(FindingKind.CLEAN_EXAMPLE_FLAGGED, definition.id, subject, rule_file))
        except SERuleEnforcerRunError:
            found.append(self._finding(FindingKind.ENFORCER_UNRUNNABLE, definition.id, enforcer.what, rule_file))
        return found

    async def _prove_rule(self, root: Path, rule_file: str, definition: RuleDefinition) -> List[RuleFinding]:
        """Prove one rule file.

        Args:
            root (Path): The root of the project.
            rule_file (str): The rule file's path.
            definition (RuleDefinition): The rule file.

        Returns:
            List[RuleFinding]: The findings of the rule.
        """
        provable = definition.provable_enforcers
        found: List[RuleFinding] = []
        if not provable and any(not enforcer.kind.is_reading for enforcer in definition.enforcers):
            found.append(
                self._finding(
                    FindingKind.ENFORCER_UNRUNNABLE, definition.id, "no enforcer runs on the examples", rule_file
                )
            )
        for enforcer in provable:
            found.extend(await self._prove_enforcer(enforcer, definition, root, rule_file))
        if found:
            self.logger.info("The rule %s does not prove itself.", definition.id)
        else:
            self.logger.info("The rule %s proves itself.", definition.id)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def output_files(self, output: str, command: EnforcerCommand) -> List[str]:
        """Read the files the output of a tool names.

        Args:
            output (str): The standard output of the tool.
            command (EnforcerCommand): The enforcer's command, which says how to read the output.

        Returns:
            List[str]: The files as the tool wrote them, in first-seen order and without duplicates.

        Raises:
            SERuleEnforcerRunError: When a SARIF or JSON output is not valid, or a SARIF document is no object.
        """
        found: List[str] = []
        match command.output:
            case OutputFormat.SARIF:
                found = self._sarif_files(self._parse_json(output))
            case OutputFormat.JSON:
                found = self._keyed_files(self._parse_json(output), command.file_key if command.file_key else "")
            case OutputFormat.LINE:
                found = self._line_files(output, command.file_pattern if command.file_pattern else "")
            case OutputFormat.EXIT_CODE:
                found = []
        files = list(dict.fromkeys(found))
        self.logger.debug("The output of the enforcer command names %d files.", len(files))
        return files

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
                outcome = self._judge_pattern(enforcer, root, relative)
            case EnforcerKind.STRUCTURE:
                outcome = self.structure.outcome(enforcer, root, relative)
            case EnforcerKind.COMMAND | EnforcerKind.TEST:
                outcome = await self._judge_command(enforcer, root, relative)
            case _:
                self.logger.error("The enforcer of kind %s has nothing to run.", enforcer.kind.value)
                raise self._refuse(enforcer)
        self.logger.debug(
            "Judged an enforcer of kind %s on %s: failed is %s.", enforcer.kind.value, relative, outcome.failed
        )
        return outcome

    async def prove(self, root: Path, settings: RulesConfig, report: RuleReport) -> RuleReport:
        """Run each provable enforcer of each rule file on its examples.

        Args:
            root (Path): The root of the project.
            settings (RulesConfig): The configuration of the rules.
            report (RuleReport): The report so far, never changed.

        Returns:
            RuleReport: A copy of the report whose findings are the earlier ones then those of the proof.
        """
        findings = list(report.findings)
        for entry in report.entries:
            definition = report.definition_of(entry.id)
            if definition is None or self._skipped(report, entry, definition):
                self.logger.debug("The rule %s is left out of the proof.", entry.id)
                continue
            rule_file = f"{settings.pages_dir}/{entry.id}.yaml"
            findings.extend(await self._prove_rule(root, rule_file, definition))
        return report.model_copy(update={"findings": findings})
