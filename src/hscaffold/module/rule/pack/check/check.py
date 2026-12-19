from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.registry.source.exception import SEPackSourceLockError
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.range.range import EngineRange
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.pack.pack import RulePack
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.rule.pack.language.language import LanguageRuleFiles


class RulePackCheck:
    """The check of the rule packs a project chose: their pins and the files of the rules they turn off (E-F7-04).

    Attributes:
        FILE (ClassVar[str]): The file of the configuration, where a pack is named.
        root (Path): The root of the project.
        source (PackSource): The lock and the store of the packs.
        languages (LanguageRuleFiles): The enforcer files of the language rules.
        pages (RulePageFile): The names of the page and the rule file of a rule.
        logger (Logger): The logger of the class.

    Notes:
        - **Each pack is judged on its own**, so that one broken pack never hides another.
        - It never calls ``PackSource.pinned``, which stops at the first bad pack of any kind.
        - It reads and writes no file, and reads the lock only when a pack comes from Git.
        - A reason names what is wrong, never a file's text.
    """

    FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        root: Path,
        source: Optional[PackSource] = None,
        languages: Optional[LanguageRuleFiles] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The root of the project.
            source (Optional[PackSource]): The lock and the store, a new one when ``None``.
            languages (Optional[LanguageRuleFiles]): The language rule files, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.source = source if source else PackSource(root)
        self.languages = languages if languages else LanguageRuleFiles(root)
        self.pages = RulePageFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, pack: RulePack, lock: Optional[PackLock]) -> Optional[str]:
        """Find what is wrong with the pin of a pack from Git.

        Args:
            pack (RulePack): The pack.
            lock (Optional[PackLock]): The lock, ``None`` when it cannot be read.

        Returns:
            Optional[str]: The sentence that names the problem, ``None`` when the pack is in order.
        """
        self.logger.debug("Judging the pin of the pack %s.", pack.name)
        if lock is None:
            return "the lock cannot be read."
        pin: Optional[PackPin] = lock.find(PackKind.RULE, pack.name)
        if pin is None:
            return "the lock has no pin of kind rule for it."
        if pack.version != pin.version:
            return f"the version {pack.version} is not the pinned version {pin.version}."
        signature = pack.signature if pack.signature is not None else PackPin.UNSIGNED
        if signature != pin.signature:
            return "the signature is not the pinned signature."
        if not self.source.store.holds(PackKind.RULE, pack.name):
            return "the stored copy is absent."
        folder = self.source.store.folder(PackKind.RULE, pack.name)
        if self.source.store.hash_of(folder) != pin.hash:
            return "the stored copy is not the pinned one."
        engine = self.source.engine_version if self.source.engine_version else PackageVersion().read()
        if not EngineRange(text=pin.engine).contains(engine):
            return f"the engine {engine} is not in the range {pin.engine}."
        return None

    def _lock(self) -> Optional[PackLock]:
        """Read the lock of the project.

        Returns:
            Optional[PackLock]: The lock, ``None`` when it cannot be read.
        """
        try:
            return self.source.lock.read(self.root)
        except SEPackSourceLockError:
            self.logger.warning("The lock of the project cannot be read.")
            return None

    def _pack_findings(self, config: HarnessConfig, packs: List[RulePack]) -> List[RuleFinding]:
        """Judge the pin of each pack that comes from Git.

        Args:
            config (HarnessConfig): The configuration of the project.
            packs (List[RulePack]): The packs of the project.

        Returns:
            List[RuleFinding]: One ``PACK_INVALID`` finding for each pack that is not in order.
        """
        git = [pack for pack in packs if not pack.is_language]
        self.logger.debug("Judging %d packs from Git of %d.", len(git), len(packs))
        if not git:
            return []
        lock = self._lock()
        findings: List[RuleFinding] = []
        for pack in git:
            reason = self._reason(pack, lock)
            if reason is not None:
                self.logger.warning("The pack %s is invalid.", pack.name)
                findings.append(
                    RuleFinding(kind=FindingKind.PACK_INVALID, subject=f"{pack.name}: {reason}", file=self.FILE)
                )
        return findings

    def _found(
        self, pack: RulePack, rule: str, config: HarnessConfig, settings: RulesConfig, report: RuleReport
    ) -> Optional[str]:
        """Find the first file that a rule turned off still has.

        Args:
            pack (RulePack): The pack that turns the rule off.
            rule (str): The rule.
            config (HarnessConfig): The configuration of the project.
            settings (RulesConfig): The settings of the rules.
            report (RuleReport): The report of the rules.

        Returns:
            Optional[str]: The project-relative path found, ``None`` when nothing is left.
        """
        self.logger.debug("Looking for the files of the rule %s turned off.", rule)
        if pack.is_language:
            files = self.languages.paths(config, pack.name, rule)[:-1]
            for path in files:
                if path.is_file():
                    return path.relative_to(self.root).as_posix()
            return None
        pages = settings.pages_dir
        if any(entry.id == rule for entry in report.entries):
            return settings.index_path
        for relative in (f"{pages}/{rule}{self.pages.SUFFIX}", f"{pages}/{rule}{self.pages.DEFINITION_SUFFIX}"):
            if (self.root / relative).is_file():
                return relative
        if rule in report.registry.rule_ids or report.registry.enforcers(rule):
            return settings.registry_path
        return None

    def _off_findings(self, config: HarnessConfig, packs: List[RulePack], report: RuleReport) -> List[RuleFinding]:
        """Find the rules turned off that still have a file.

        Args:
            config (HarnessConfig): The configuration of the project.
            packs (List[RulePack]): The packs of the project.
            report (RuleReport): The report of the rules.

        Returns:
            List[RuleFinding]: One ``RULE_OFF_PRESENT`` finding for each such rule.
        """
        settings = config.rules if config.rules is not None else RulesConfig()
        seen: Set[str] = set()
        findings: List[RuleFinding] = []
        for pack in packs:
            for off in pack.off:
                if off.rule in seen:
                    continue
                found = self._found(pack, off.rule, config, settings, report)
                if found is not None:
                    seen.add(off.rule)
                    self.logger.warning("The rule %s is off and still has a file.", off.rule)
                    findings.append(
                        RuleFinding(kind=FindingKind.RULE_OFF_PRESENT, rule_id=off.rule, subject=found, file=found)
                    )
        return findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, config: HarnessConfig, report: RuleReport) -> List[RuleFinding]:
        """Find the gaps of the rule packs of a project.

        Args:
            config (HarnessConfig): The configuration of the project.
            report (RuleReport): The report of the rules, which holds the index and the registry.

        Returns:
            List[RuleFinding]: The invalid packs, then the rules turned off that came back, none when the project
                names no pack.
        """
        if config.rules is None or config.rules.packs is None:
            self.logger.debug("The project names no rule pack.")
            return []
        packs = config.rules.packs
        found = self._pack_findings(config, packs) + self._off_findings(config, packs, report)
        self.logger.info("Checked %d rule packs and found %d gaps.", len(packs), len(found))
        return found
