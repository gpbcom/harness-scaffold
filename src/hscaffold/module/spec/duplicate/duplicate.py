from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.duplicate.enums import DuplicateReason, DuplicateStatus
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.check.structure.reference.id import SpecIdCheck
from hscaffold.module.spec.duplicate.agent.agent import DuplicateAgent
from hscaffold.module.spec.duplicate.candidate.candidate import CandidatePairs
from hscaffold.module.spec.duplicate.edit.edit import DuplicateEdits
from hscaffold.module.spec.duplicate.exception import SEDuplicateAgentFailed, SEDuplicateError
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.name.name import PageName


class DuplicateCheck(SemanticCheck):
    """The semantic check that finds persona or entity pages that may describe one thing (BR-F4-14, UC-F4-12).

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        FINDING (ClassVar[str]): The template of the finding.
        NAME_WHY (ClassVar[str]): Why two pages with alike names are a pair.
        ALIAS_WHY (ClassVar[str]): Why two pages named by a name and its alias are a pair.
        FIELDS_WHY (ClassVar[str]): The template of why two entities sharing fields are a pair.
        USE_CASES_WHY (ClassVar[str]): The template of why two personas cited by the same use cases are a pair.
        MERGE_LABEL (ClassVar[str]): The template of the label of the option that merges the pages.
        DIFFER_LABEL (ClassVar[str]): The label of the option that keeps both pages.
        ALIAS_LABEL (ClassVar[str]): The template of the label of the option that records an alias.
        SKIPPED_NOTICE (ClassVar[str]): The template of the notice for the pages left out.
        UNCONFIRMED_NOTICE (ClassVar[str]): The template of the notice for the pairs the agent did not review.
        adapter (Optional[AiToolAdapter]): The adapter given, if any.
        lookup (AdapterLookup): The loader of the adapters.
        notices (List[str]): The warnings of the last run, one line each.
        logger (Logger): The logger of the check.

    Notes:
        - **The check asks and never changes a page**: it writes no file, and the agent never picks an option (D58).
        - It logs counts only, never the text of a page.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DUPLICATE
    FINDING: ClassVar[str] = (
        "{status} duplicate {kind}: {first_id} {first_name} ({first}) and {second_id} {second_name} ({second}) {why}."
    )
    NAME_WHY: ClassVar[str] = "have the same name"
    ALIAS_WHY: ClassVar[str] = "are a name and its glossary alias"
    FIELDS_WHY: ClassVar[str] = "share the fields {shared}"
    USE_CASES_WHY: ClassVar[str] = "are cited by the same use cases {shared}"
    MERGE_LABEL: ClassVar[str] = "Merge {second_id} into {first_id}"
    DIFFER_LABEL: ClassVar[str] = "Keep both and say on each how they differ"
    ALIAS_LABEL: ClassVar[str] = "Record {second_name} as an alias of {first_name} in the glossary"
    SKIPPED_NOTICE: ClassVar[str] = "The duplicate check skipped {count} pages whose IDs check fails: {pages}."
    UNCONFIRMED_NOTICE: ClassVar[str] = "The agent could not confirm {count} duplicate pairs, kept as possible."

    def __init__(
        self,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            adapter (Optional[AiToolAdapter]): The adapter of the AI tool, the first configured one when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _document(self, tree: SpecTree, relative: str) -> SpecDocument:
        """Find a page of a tree by its relative path.

        Args:
            tree (SpecTree): The parsed specifications.
            relative (str): The relative path of the page.

        Returns:
            SpecDocument: The page.

        Raises:
            SEDuplicateError: If the tree has no page by that path.
        """
        for document in tree.pages():
            if document.relative == relative:
                return document
        self.logger.error("A page of a duplicate pair is not in the tree.")
        raise SEDuplicateError("A page of a duplicate pair is not in the tree.", "Run the check again.")

    def _why(self, pair: DuplicatePair) -> str:
        """Say why the two pages of a pair look like one thing.

        Args:
            pair (DuplicatePair): The pair.

        Returns:
            str: The text of each reason, in reason order.
        """
        shared = ", ".join(pair.shared)
        texts: List[str] = []
        for reason in pair.reasons:
            match reason:
                case DuplicateReason.NAME:
                    texts.append(self.NAME_WHY)
                case DuplicateReason.ALIAS:
                    texts.append(self.ALIAS_WHY)
                case DuplicateReason.FIELDS:
                    texts.append(self.FIELDS_WHY.format(shared=shared))
                case DuplicateReason.USE_CASES:
                    texts.append(self.USE_CASES_WHY.format(shared=shared))
        self.logger.debug("A pair has %d reasons.", len(texts))
        return ", ".join(texts)

    def _routing(self, config: HarnessConfig) -> AgentRouting:
        """Build the routing of the agent, onto the adapter given when there is one.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AgentRouting: The routing, which runs every tool of ``ai-tools`` on the adapter given, if any.
        """
        if self.adapter is None:
            self.logger.debug("Routing the agent by the configuration.")
            return AgentRouting(config)
        self.logger.debug("Routing the agent to the adapter given.")
        return AgentRouting(config, adapters={name: self.adapter for name in AgentRouting(config).tool_names()})

    async def _review_all(
        self, config: HarnessConfig, tree: SpecTree, pairs: Sequence[DuplicatePair]
    ) -> Tuple[List[DuplicatePair], int]:
        """Have the agent review each pair, in order.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            tree (SpecTree): The parsed specifications, whose folder is the project of the calls.
            pairs (Sequence[DuplicatePair]): The pairs, in order.

        Returns:
            Tuple[List[DuplicatePair], int]: The pairs kept, and how many of them the agent failed on.
        """
        agent = DuplicateAgent(config, tree.folder, routing=self._routing(config))
        kept: List[DuplicatePair] = []
        failed = 0
        for number, pair in enumerate(pairs, start=1):
            first_text = self._document(tree, pair.first).text
            second_text = self._document(tree, pair.second).text
            try:
                reviewed = await agent.review(pair, first_text, second_text, number)
            except SEDuplicateAgentFailed:
                self.logger.warning("The agent failed on pair %d, which stays possible.", number)
                failed += 1
                kept.append(pair)
                continue
            if reviewed.status != DuplicateStatus.CLEARED:
                kept.append(reviewed)
        self.logger.info("The agent kept %d of %d pairs.", len(kept), len(pairs))
        return kept, failed

    ############################
    # Publicly Exposed Methods #
    ############################

    def candidates(self, tree: SpecTree) -> List[DuplicatePair]:
        """Find the possible pairs, leaving out the pages whose IDs check fails.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[DuplicatePair]: The pairs, all possible.
        """
        failing = {finding.page for finding in SpecIdCheck().check(tree)}
        documents = [document for document in tree.pages() if document.relative not in failing]
        skipped = sorted(document.relative for document in tree.pages() if document.relative in failing)
        if skipped:
            self.notices.append(self.SKIPPED_NOTICE.format(count=len(skipped), pages=", ".join(skipped)))
            self.logger.warning("Skipped %d pages whose IDs check fails.", len(skipped))
        finder = CandidatePairs(tree)
        found = finder.candidates(documents)
        self.notices.extend(finder.notices)
        self.logger.info("Found %d duplicate pairs in %d pages.", len(found), len(documents))
        return found

    def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]:
        """Find the adapter that confirms the pairs.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Optional[AiToolAdapter]: The adapter given, else the one of the first configured tool, else ``None``.
        """
        if self.adapter is not None:
            self.logger.debug("Using the adapter given.")
            return self.adapter
        adapters = self.lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        if not adapters:
            self.logger.debug("The configuration lists no AI tool.")
            return None
        self.logger.debug("Using the adapter of %s.", adapters[0].ID)
        return adapters[0]

    def confirm(self, tree: SpecTree, config: HarnessConfig, pairs: Sequence[DuplicatePair]) -> List[DuplicatePair]:
        """Have the AI coding tool confirm or clear each pair, when one is set up.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The validated ``harness.yaml``.
            pairs (Sequence[DuplicatePair]): The pairs to review.

        Returns:
            List[DuplicatePair]: The pairs that were not cleared.

        Raises:
            SEDuplicateError: If a page of a pair to review is not in the tree.
        """
        if not pairs:
            return []
        try:
            adapter = self.adapter_for(config)
        except SEError as error:
            self.logger.warning("The adapter lookup failed with %s.", type(error).__name__)
            self.notices.append(self.UNCONFIRMED_NOTICE.format(count=len(pairs)))
            return list(pairs)
        if adapter is None:
            self.logger.info("No AI tool is set up, so %d pairs stay possible.", len(pairs))
            return list(pairs)
        kept, failed = asyncio.run(self._review_all(config, tree, pairs))
        if failed:
            self.notices.append(self.UNCONFIRMED_NOTICE.format(count=failed))
        return kept

    def finding(self, tree: SpecTree, pair: DuplicatePair) -> ClarificationFinding:
        """Turn one pair into a clarification finding with its three options.

        Args:
            tree (SpecTree): The parsed specifications.
            pair (DuplicatePair): The pair.

        Returns:
            ClarificationFinding: The finding, on the title of the first page, the recommended option first.

        Raises:
            SEDuplicateError: If a page of the pair is not in the tree.
        """
        first = self._document(tree, pair.first)
        second = self._document(tree, pair.second)
        names = PageName(tree)
        first_name, second_name = names.of(first), names.of(second)
        text = self.FINDING.format(
            status="Confirmed" if pair.status == DuplicateStatus.CONFIRMED else "Possible",
            kind=pair.kind.value,
            first_id=pair.first_id,
            first_name=first_name,
            first=pair.first,
            second_id=pair.second_id,
            second_name=second_name,
            second=pair.second,
            why=self._why(pair),
        )
        edits = DuplicateEdits(tree)
        moves = edits.merge(pair)
        options = [
            ClarificationOption(
                label=self.MERGE_LABEL.format(second_id=pair.second_id, first_id=pair.first_id),
                edit=moves[0] if moves else None,
                more_edits=moves[1:],
            ),
            ClarificationOption(label=self.DIFFER_LABEL),
            ClarificationOption(
                label=self.ALIAS_LABEL.format(second_name=second_name, first_name=first_name),
                edit=edits.alias(pair, first_name, second_name),
            ),
        ]
        self.logger.debug("Built a finding with %d options.", len(options))
        return self._clarification(first, first.title_line, text, options)

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Find the duplicate persona and entity pages and ask what to do with each pair.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[ClarificationFinding]: One finding per pair kept, in candidate order.
        """
        self.notices = []
        kept = self.confirm(tree, config, self.candidates(tree))
        findings = [self.finding(tree, pair) for pair in kept]
        self.logger.info("Raised %d duplicate questions.", len(findings))
        return findings
