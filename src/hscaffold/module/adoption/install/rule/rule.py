from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.adoption.install.rendering.rendering import RenderedRuleFiles
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile


class AdoptedRuleFiles:
    """The rule index, pages and enforcement registry of the kept rules of an adoption, rendered, never written.

    Attributes:
        KEPT (ClassVar[Tuple[ExtractedRuleStatus, ...]]): The statuses of the rules that are installed.
        PREFIX (ClassVar[str]): The prefix of the IDs of the adopted rules.
        SENTENCE_END (ClassVar[str]): The pattern of the space that follows the end of a sentence.
        root (Path): The project root.
        text (TextFile): The reader of the existing files.
        pages (RulePageFile): The renderer of the pages.
        index (RuleIndexFile): The reader of the index and the renderer of its entries.
        registry (EnforcementRegistryFile): The reader and renderer of the enforcement registry.
        logger (Logger): The logger of the class.

    Notes:
        - **No rule text is logged**, only counts.
        - An existing index and registry are kept, and only what they lack is added.
    """

    KEPT: ClassVar[Tuple[ExtractedRuleStatus, ...]] = (ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.EDITED)
    PREFIX: ClassVar[str] = "AR"
    SENTENCE_END: ClassVar[str] = r"(?<=[.!?])\s+"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the renderer.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.text = TextFile()
        self.pages = RulePageFile(self.text)
        self.index = RuleIndexFile(root, pages=self.pages, text=self.text)
        self.registry = EnforcementRegistryFile(self.text)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entry(self, rule: ExtractedRule) -> RuleEntry:
        """Build the index entry of a rule.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            RuleEntry: The entry, titled by the first sentence of the statement, its blank lines left out.
        """
        title = re.split(self.SENTENCE_END, " ".join(rule.statement.split()))[0].rstrip(".")
        statement = "\n".join(line.rstrip() for line in rule.statement.splitlines() if line.strip())
        self.logger.debug("Built the entry of %s.", rule.id)
        return RuleEntry(id=self.harness_id(rule), title=title, statement=statement)

    def _cite(self, source: RuleSource) -> str:
        """Cite one source of a rule (BR-F2-02).

        Args:
            source (RuleSource): The source.

        Returns:
            str: ``path:line``, or the path and the setting when the source has no line.
        """
        if source.line_start is not None:
            return f"- `{source.path}:{source.line_start}`"
        self.logger.debug("A source of kind %s has no line.", source.kind.value)
        return f"- `{source.path}`" + (f", setting `{source.setting}`" if source.setting else "")

    def _page(self, rule: ExtractedRule, entry: RuleEntry) -> RulePage:
        """Build the page of a rule.

        Args:
            rule (ExtractedRule): The rule.
            entry (RuleEntry): Its index entry.

        Returns:
            RulePage: The page, whose Check part names the enforcers or says there are none (BR-F2-04).
        """
        cited = "\n".join(self._cite(source) for source in rule.sources)
        if rule.enforcers:
            check = f"Enforced by: {', '.join(rule.enforcers)}."
        else:
            check = "No enforcer: this rule is unenforced."
        self.logger.debug("Built the page of %s, %d sources.", entry.id, len(rule.sources))
        return RulePage(
            id=entry.id,
            title=entry.title,
            rule=rule.statement,
            why=f"Adopted from the project, where it comes from:\n\n{cited}",
            check=check,
        )

    def _index_text(self, settings: RulesConfig, entries: List[RuleEntry]) -> str:
        """Give the text of the index once the entries it lacks are appended.

        Args:
            settings (RulesConfig): The settings of the rules.
            entries (List[RuleEntry]): The entries of the kept rules.

        Returns:
            str: The whole text of the index.

        Raises:
            SETextFileUnreadable: If the index cannot be read.
            SERuleIndexMalformedError: If the existing index is malformed.
        """
        path = self.root / settings.index_path
        known = {entry.id for entry in self.index.entries(path)}
        missing = [entry for entry in entries if entry.id not in known]
        current = self.text.read(path) if path.exists() else f"{self.index.HEADER}\n"
        if missing and not current.endswith("\n"):
            current += "\n"
        folder = self.root / settings.pages_dir
        added = "".join(
            self.index.render_entry(entry, self.index.link(path, self.pages.page_path(folder, entry.id)))
            for entry in missing
        )
        self.logger.debug("Appending %d entries to the index.", len(missing))
        return current + added

    def _registry_text(self, settings: RulesConfig, entries: List[RuleEntry]) -> str:
        """Give the text of the registry once the rules it lacks are listed, with no enforcer entry.

        Args:
            settings (RulesConfig): The settings of the rules.
            entries (List[RuleEntry]): The entries of the kept rules.

        Returns:
            str: The whole text of the registry.

        Raises:
            SETextFileUnreadable: If the registry cannot be read.
            SERuleRegistryUnreadableError: If the existing registry is invalid.
        """
        known = self.registry.load(self.root / settings.registry_path)
        listed = {rule.rule_id for rule in known.rules}
        missing = [
            RuleEnforcement(rule_id=rule_id)
            for rule_id in dict.fromkeys(entry.id for entry in entries)
            if rule_id not in listed
        ]
        self.logger.debug("Adding %d rules to the registry.", len(missing))
        return self.registry.render(EnforcementRegistry(rules=[*known.rules, *missing]))

    ############################
    # Publicly Exposed Methods #
    ############################

    def harness_id(self, rule: ExtractedRule) -> str:
        """Give the ID of a rule in the harness.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: The ``AR`` prefix and the number without leading zero, ``AR-04`` giving ``AR-4``.
        """
        return f"{self.PREFIX}-{int(rule.id.rpartition('-')[2])}"

    def render(self, config: HarnessConfig, rules: Sequence[ExtractedRule]) -> RenderedRuleFiles:
        """Render the rule files of the confirmed and edited rules, writing nothing.

        Args:
            config (HarnessConfig): The configuration, whose rules section gives the paths.
            rules (Sequence[ExtractedRule]): The rules of the adoption.

        Returns:
            RenderedRuleFiles: The text of each file by project-relative POSIX path, empty when no rule is kept.

        Raises:
            SETextFileUnreadable: If an existing file cannot be read.
            SERuleIndexMalformedError: If the existing index is malformed.
            SERuleRegistryUnreadableError: If the existing registry is invalid.
        """
        kept = [rule for rule in rules if rule.status in self.KEPT]
        if not kept:
            self.logger.info("No rule is kept, so no rule file is rendered.")
            return RenderedRuleFiles()
        settings = config.rules or RulesConfig()
        entries = [self._entry(rule) for rule in kept]
        folder = Path(settings.pages_dir)
        files = {settings.index_path: self._index_text(settings, entries)}
        for rule, entry in zip(kept, entries, strict=True):
            page_path = self.pages.page_path(folder, entry.id).as_posix()
            files[page_path] = self.pages.render_page(self._page(rule, entry))
        files[settings.registry_path] = self._registry_text(settings, entries)
        self.logger.info("Rendered %d rule files for %d rules.", len(files), len(kept))
        return RenderedRuleFiles(texts=[TextEntry(key=path, value=text) for path, text in files.items()])
