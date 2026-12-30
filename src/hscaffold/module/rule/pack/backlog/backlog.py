from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, NoReturn, Optional, Sequence, Set, Tuple

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileError
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind, RuleSeverity
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.model.module.rule.scope.scope import RuleScope
from hscaffold.module.rule.enforcer.enforcer import RuleEnforcer
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.pack.exception import SERulePackBacklogUnreadableError
from hscaffold.module.setup.generation.pack.set import PackSet


class RuleBacklogFile:
    """The backlog of a rule: the files that already break it, read, written, listed and judged here (BR-F7-08).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the backlogs, below the folder of the rules.
        LEFT_OUT (ClassVar[Tuple[str, ...]]): The folder names that are never part of the project's files.
        GIT_LISTING (ClassVar[List[str]]): The Git arguments that list the files of a project.
        root (Path): The root of the project.
        enforcer (RuleEnforcer): Judges the enforcers on one file.
        text (TextFile): Reads and writes the files.
        packs (PackSet): The language packs of the project.
        git (GitProcess): Runs Git.
        logger (Logger): Logger instance.

    Notes:
        - The backlog only shrinks: ``review`` writes ``RuleBacklog.shrunk``, never a file added.
        - Git runs through ``GitProcess``. When it is absent, fails or its output cannot be trusted,
          the folders are walked and a ``WARNING`` is logged.
        - **No file text is logged.**
    """

    FOLDER: ClassVar[str] = "backlogs"
    LEFT_OUT: ClassVar[Tuple[str, ...]] = (".git", ".hscaffold")
    GIT_LISTING: ClassVar[List[str]] = ["ls-files", "--cached", "--others", "--exclude-standard", "-z"]

    def __init__(
        self,
        root: Path,
        enforcer: Optional[RuleEnforcer] = None,
        text: Optional[TextFile] = None,
        packs: Optional[PackSet] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the backlog reader.

        Args:
            root (Path): The root of the project.
            enforcer (Optional[RuleEnforcer]): The judge of the enforcers, a new one when ``None``.
            text (Optional[TextFile]): The reader of the files, a new one when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            git (Optional[GitProcess]): The runner of Git, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.text = text if text else TextFile()
        self.enforcer = enforcer if enforcer else RuleEnforcer(text=self.text)
        self.packs = packs if packs else PackSet()
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, rule_id: str, cause: str, error: Optional[BaseException] = None) -> NoReturn:
        """Log an unusable backlog and raise its error.

        Args:
            rule_id (str): The rule.
            cause (str): The sentence that names what is wrong.
            error (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SERulePackBacklogUnreadableError: Always.
        """
        self.logger.error("The backlog of %s is unreadable.", rule_id)
        raise SERulePackBacklogUnreadableError(cause, "Fix or remove the backlog file.") from error

    def _left_out(self, relative: str, settings: RulesConfig) -> bool:
        """Tell whether a path is never part of the project's files.

        Args:
            relative (str): The project-relative POSIX path.
            settings (RulesConfig): The configuration of the rules.

        Returns:
            bool: ``True`` for a path below a left-out folder, the folder of the rules or the folder of the pages.
        """
        if any(part in self.LEFT_OUT for part in relative.split("/")):
            self.logger.debug("A listed path is below a left-out folder.")
            return True
        for folder in (settings.rules_dir, settings.pages_dir):
            base = folder.strip("/")
            if relative == base or relative.startswith(base + "/"):
                return True
        return False

    def _regular(self, relative: str) -> bool:
        """Tell whether a path is a regular file that is not a symbolic link.

        Args:
            relative (str): The project-relative POSIX path.

        Returns:
            bool: ``True`` when it exists as a file and is no link.
        """
        path = self.root / relative
        regular = path.is_file() and not path.is_symlink()
        self.logger.debug("A listed path is a regular file: %s.", regular)
        return regular

    def _kept(self, names: Sequence[str], settings: RulesConfig) -> List[str]:
        """Keep the names that are files of the project.

        Args:
            names (Sequence[str]): Candidate project-relative POSIX paths.
            settings (RulesConfig): The configuration of the rules.

        Returns:
            List[str]: The sorted, unique regular files that are not left out.
        """
        kept = {name for name in names if not self._left_out(name, settings) and self._regular(name)}
        self.logger.debug("Kept %d of %d listed files.", len(kept), len(names))
        return sorted(kept)

    def _walk(self, settings: RulesConfig) -> List[str]:
        """Walk the folders of the project.

        Args:
            settings (RulesConfig): The configuration of the rules.

        Returns:
            List[str]: The sorted project-relative POSIX paths of the regular files.
        """
        names: List[str] = []
        for folder, folders, files in os.walk(self.root, followlinks=False):
            folders[:] = [name for name in folders if name not in self.LEFT_OUT]
            base = Path(folder).relative_to(self.root)
            names.extend((base / name).as_posix() for name in files)
        self.logger.debug("Walked the folders and found %d files.", len(names))
        return self._kept(names, settings)

    def _readable(self, definition: RuleDefinition, kind: EnforcerKind, relative: str) -> bool:
        """Tell whether a pattern enforcer can judge a file, which must be UTF-8 text.

        Args:
            definition (RuleDefinition): The rule file.
            kind (EnforcerKind): The kind of the enforcer.
            relative (str): The project-relative POSIX path.

        Returns:
            bool: ``False`` when a pattern enforcer would meet a file that is not UTF-8 text.
        """
        if kind is not EnforcerKind.PATTERN:
            return True
        try:
            self.text.read(self.root / relative)
        except SETextFileError:
            self.logger.debug("The rule %s skips a file that is not UTF-8 text.", definition.id)
            return False
        return True

    def _finding(self, kind: FindingKind, rule_id: str, subject: str, file: str) -> RuleFinding:
        """Build one finding and log it.

        Args:
            kind (FindingKind): The kind of gap.
            rule_id (str): The rule.
            subject (str): What the finding names.
            file (str): The file concerned.

        Returns:
            RuleFinding: The finding.
        """
        self.logger.warning("The rule %s has a finding of kind %s.", rule_id, kind.value)
        return RuleFinding(kind=kind, rule_id=rule_id, subject=subject, file=file)

    async def _listed_by_git(self, settings: RulesConfig) -> Optional[List[str]]:
        """List the files with Git.

        Args:
            settings (RulesConfig): The configuration of the rules.

        Returns:
            Optional[List[str]]: The files, or ``None`` when Git is absent, fails or its output cannot be trusted.
        """
        try:
            output = (await self.git.call_bytes(list(self.GIT_LISTING), self.root)).decode("utf-8")
        except SEGitError:
            self.logger.warning("Git cannot list the files, so the folders are walked.")
            return None
        except UnicodeDecodeError:
            self.logger.warning("The output of Git cannot be trusted, so the folders are walked.")
            return None
        if output and not output.endswith("\0"):
            self.logger.warning("The output of Git cannot be trusted, so the folders are walked.")
            return None
        names = [name for name in output.split("\0") if name]
        self.logger.debug("Git lists %d files.", len(names))
        return self._kept(names, settings)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, settings: RulesConfig, rule_id: str) -> Path:
        """Give the file of the backlog of a rule.

        Args:
            settings (RulesConfig): The configuration of the rules.
            rule_id (str): The rule.

        Returns:
            Path: ``<root>/<rules folder>/backlogs/<rule id>.yaml``.
        """
        return self.root / settings.rules_dir / self.FOLDER / f"{rule_id}.yaml"

    def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]:
        """Read the backlog of a rule.

        Args:
            settings (RulesConfig): The configuration of the rules.
            rule_id (str): The rule.

        Returns:
            Optional[RuleBacklog]: The backlog, ``None`` when the file is absent.

        Raises:
            SERulePackBacklogUnreadableError: When the file is unreadable, invalid or holds another rule.
        """
        path = self.path(settings, rule_id)
        if not path.is_file():
            self.logger.debug("The rule %s has no backlog file.", rule_id)
            return None
        try:
            data = yaml.safe_load(self.text.read(path))
        except (SETextFileError, yaml.YAMLError) as error:
            self._unreadable(rule_id, f"Cannot read the backlog of {rule_id}.", error)
        if not isinstance(data, dict):
            self._unreadable(rule_id, f"The backlog of {rule_id} is no mapping.")
        try:
            backlog = RuleBacklog.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self._unreadable(rule_id, f"The backlog of {rule_id} is invalid.", error)
        if backlog.rule != rule_id:
            self._unreadable(rule_id, f"The backlog of {rule_id} holds the rule {backlog.rule}.")
        self.logger.info("Read the backlog of %s with %d files.", rule_id, len(backlog.files))
        return backlog

    def render(self, backlog: RuleBacklog) -> str:
        """Render a backlog as YAML.

        Args:
            backlog (RuleBacklog): The backlog.

        Returns:
            str: The keys ``rule`` and ``files``, and one final line end.
        """
        self.logger.debug("Rendering the backlog of %s.", backlog.rule)
        return yaml.safe_dump({"rule": backlog.rule, "files": list(backlog.files)}, sort_keys=False, allow_unicode=True)

    def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]:
        """Keep the files a rule covers.

        Args:
            config (HarnessConfig): The configuration of the project.
            scope (RuleScope): The scope of the rule.
            files (Sequence[str]): The project-relative POSIX paths.

        Returns:
            List[str]: The files the scope covers, and with an extension of one of its languages when it has any.
        """
        extensions: Set[str] = set()
        if scope.languages:
            for pack in self.packs.packs(config):
                description = pack.describe()
                if description.id in scope.languages:
                    extensions.update(description.extensions)
        kept = [
            name
            for name in files
            if scope.covers(name) and (not scope.languages or any(name.endswith(ext) for ext in extensions))
        ]
        self.logger.debug("%d of %d files are in the scope.", len(kept), len(files))
        return kept

    async def project_files(self, config: HarnessConfig) -> List[str]:
        """List the regular files of the project.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[str]: The sorted project-relative POSIX paths, from Git or, when it cannot answer, a walk.
        """
        settings = config.rules if config.rules is not None else RulesConfig()
        listed = await self._listed_by_git(settings)
        if listed is None:
            return self._walk(settings)
        self.logger.info("Listed %d files with Git.", len(listed))
        return listed

    async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]:
        """Find the files for which one provable enforcer fails.

        Args:
            definition (RuleDefinition): The rule file.
            files (Sequence[str]): The project-relative POSIX paths to judge.

        Returns:
            List[str]: The sorted files that break the rule.

        Raises:
            SERuleEnforcerRunError: When a command cannot run.
        """
        found: Set[str] = set()
        for enforcer in definition.provable_enforcers:
            for relative in files:
                if relative in found or not self._readable(definition, enforcer.kind, relative):
                    continue
                outcome = await self.enforcer.judge(enforcer, self.root, relative)
                if outcome.failed:
                    found.add(relative)
        self.logger.info("%d files break the rule %s.", len(found), definition.id)
        return sorted(found)

    async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport:
        """Judge the backlog of each rule that has one, and let it shrink.

        Args:
            config (HarnessConfig): The configuration of the project.
            report (RuleReport): The report so far, never changed.

        Returns:
            RuleReport: A copy with the shrunk backlogs and the findings, equal to the report when no rule has one.

        Notes:
            - The files of the project are listed at most once, and not at all when no rule has a backlog.
        """
        settings = config.rules if config.rules is not None else RulesConfig()
        findings = list(report.findings)
        backlogs = list(report.backlogs)
        listing: Optional[List[str]] = None
        self.logger.debug("Reviewing the backlogs of %d rules.", len(report.entries))
        for entry in report.entries:
            definition = report.definition_of(entry.id)
            if entry.retired or definition is None:
                continue
            backlog = self.read(settings, entry.id)
            if backlog is None:
                continue
            if listing is None:
                listing = await self.project_files(config)
            path = self.path(settings, entry.id)
            try:
                breaking = await self.breaking(definition, self.in_scope(config, definition.scope, listing))
            except SERuleEnforcerRunError as error:
                where = path.relative_to(self.root).as_posix()
                findings.append(self._finding(FindingKind.ENFORCER_UNRUNNABLE, entry.id, type(error).__name__, where))
                continue
            shrunk = backlog.shrunk(breaking)
            if shrunk != backlog:
                self.text.replace_text(path, self.render(shrunk))
            backlogs = [item for item in backlogs if item.rule != entry.id] + [shrunk]
            for name in backlog.new_breaks(breaking):
                findings.append(self._finding(FindingKind.RULE_BROKEN, entry.id, name, name))
            if definition.severity is RuleSeverity.ERROR:
                for name in shrunk.files:
                    findings.append(self._finding(FindingKind.BACKLOG_OPEN, entry.id, name, name))
        return report.model_copy(update={"findings": findings, "backlogs": backlogs})
