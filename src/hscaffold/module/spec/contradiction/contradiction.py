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
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.contradiction.candidate.candidate import ContradictionCandidate
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.check.structure.reference.id import SpecIdCheck
from hscaffold.module.spec.contradiction.agent.agent import ContradictionAgent
from hscaffold.module.spec.contradiction.exception import SEContradictionAgentFailed, SEContradictionError
from hscaffold.module.spec.contradiction.pair.pair import CitingPairs
from hscaffold.module.spec.contradiction.value.value import StatementValues
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class ContradictionCheck(SemanticCheck):
    """The semantic check that finds statements of two pages that contradict each other (UC-F4-09).

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        FINDING (ClassVar[str]): The template of the finding.
        FIRST_LABEL (ClassVar[str]): The template of the label of the option that keeps the first page.
        SECOND_LABEL (ClassVar[str]): The template of the label of the option that keeps the second page.
        BOTH_LABEL (ClassVar[str]): The label of the option that keeps both.
        NEITHER_LABEL (ClassVar[str]): The label of the option where the person writes a new value.
        SKIPPED_NOTICE (ClassVar[str]): The template of the notice for the pages left out.
        UNCONFIRMED_NOTICE (ClassVar[str]): The template of the notice for the candidates the agent did not review.
        adapter (Optional[AiToolAdapter]): The adapter given, if any.
        lookup (AdapterLookup): The loader of the adapters.
        values (Optional[StatementValues]): The reader of the values of a line, if given.
        notices (List[str]): The warnings of the last run, one line each.
        logger (Logger): The logger of the check.

    Notes:
        - **The check asks and never changes a page or the behaviour the pages state** (BR-F4-08, D47).
        - It writes no file, and it logs counts only, never a statement.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.CONTRADICTION
    FINDING: ClassVar[str] = (
        '{status} contradiction on {ids}: {first_page} line {first_line} says "{first_text}", '
        '{second_page} line {second_line} says "{second_text}".'
    )
    FIRST_LABEL: ClassVar[str] = "The first page holds: {page}"
    SECOND_LABEL: ClassVar[str] = "The second page holds: {page}"
    BOTH_LABEL: ClassVar[str] = "Both hold, for different cases"
    NEITHER_LABEL: ClassVar[str] = "Neither: I will write a new value"
    SKIPPED_NOTICE: ClassVar[str] = "The contradiction search skipped {count} pages whose IDs check fails: {pages}."
    UNCONFIRMED_NOTICE: ClassVar[str] = (
        "The agent could not confirm {count} contradiction candidates, kept as possible."
    )

    def __init__(
        self,
        adapter: Optional[AiToolAdapter] = None,
        lookup: Optional[AdapterLookup] = None,
        values: Optional[StatementValues] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            adapter (Optional[AiToolAdapter]): The adapter of the AI tool, the first configured one when ``None``.
            lookup (Optional[AdapterLookup]): The loader of the adapters, a new one when ``None``.
            values (Optional[StatementValues]): The reader of the values of a line, the default one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.adapter = adapter
        self.lookup = lookup if lookup else AdapterLookup()
        self.values = values
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _swap(self, line: str, old: str, new: str) -> Optional[str]:
        """Replace one span of a line by another, only when the span occurs once.

        Args:
            line (str): The line.
            old (str): The span to replace.
            new (str): The span to put instead.

        Returns:
            Optional[str]: The new line, or ``None`` when ``old`` does not occur exactly once.
        """
        if line.count(old) != 1:
            self.logger.debug("A span occurs %d times in its line, so no edit is proposed.", line.count(old))
            return None
        return line.replace(old, new)

    def _edit(
        self, tree: SpecTree, candidate: ContradictionCandidate, toward_first: bool
    ) -> Optional[ClarificationEdit]:
        """Build the edit that gives the values of one page to the other.

        Args:
            tree (SpecTree): The parsed specifications.
            candidate (ContradictionCandidate): The candidate.
            toward_first (bool): ``True`` to change the first page, ``False`` to change the second.

        Returns:
            Optional[ClarificationEdit]: The edit, or ``None`` when a span is not unique or nothing differs.
        """
        values = self.values if self.values else StatementValues()
        target = candidate.first if toward_first else candidate.second
        document = self._document(tree, target.page)
        if document is None or target.line > len(document.lines):
            self.logger.debug("The page of an edit was not found.")
            return None
        before = document.lines[target.line - 1]
        after = before
        pairs = values.differences(candidate.first.values, candidate.second.values)
        for first_value, second_value in pairs:
            old, new = (first_value, second_value) if toward_first else (second_value, first_value)
            swapped = self._swap(after, old.span, new.span)
            if swapped is None:
                return None
            after = swapped
        if after == before:
            self.logger.debug("An edit would change nothing, so none is proposed.")
            return None
        self.logger.debug(
            "Built an edit of %d values from %s.", len(pairs), "the second" if toward_first else "the first"
        )
        return ClarificationEdit(page=target.page, line=target.line, before=before, after=after)

    def _document(self, tree: SpecTree, relative: str) -> Optional[SpecDocument]:
        """Find a page of a tree by its relative path.

        Args:
            tree (SpecTree): The parsed specifications.
            relative (str): The relative path of the page.

        Returns:
            Optional[SpecDocument]: The page, or ``None`` when the tree has none by that path.
        """
        for document in tree.pages():
            if document.relative == relative:
                return document
        self.logger.debug("No page of the tree has the relative path asked.")
        return None

    def _routing(self, config: HarnessConfig) -> AgentRouting:
        """Build the routing of the calls, with the adapter given standing for every tool.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            AgentRouting: The routing.
        """
        if self.adapter is None:
            self.logger.debug("Routing the calls as the configuration says.")
            return AgentRouting(config)
        self.logger.debug("Routing every tool to the adapter given.")
        return AgentRouting(config, adapters={name: self.adapter for name in AgentRouting(config).tool_names()})

    async def _review_all(
        self, config: HarnessConfig, tree: SpecTree, candidates: Sequence[ContradictionCandidate]
    ) -> Tuple[List[ContradictionCandidate], int]:
        """Have the agent review each candidate, in order.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            tree (SpecTree): The parsed specifications, whose folder the calls are made for.
            candidates (Sequence[ContradictionCandidate]): The candidates, in order.

        Returns:
            Tuple[List[ContradictionCandidate], int]: The candidates kept, and how many of them the agent failed on.
        """
        agent = ContradictionAgent(config, tree.folder, routing=self._routing(config))
        kept: List[ContradictionCandidate] = []
        failed = 0
        for number, candidate in enumerate(candidates, start=1):
            try:
                reviewed = await agent.review(candidate, number)
            except SEContradictionAgentFailed:
                self.logger.warning("The agent failed on candidate %d, which stays possible.", number)
                failed += 1
                kept.append(candidate)
                continue
            if reviewed.status != ContradictionStatus.CLEARED:
                kept.append(reviewed)
        self.logger.info("The agent kept %d of %d candidates.", len(kept), len(candidates))
        return kept, failed

    ############################
    # Publicly Exposed Methods #
    ############################

    def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]:
        """Find the pairs of statements that may contradict, leaving out the pages whose IDs check fails.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[ContradictionCandidate]: The candidates, all possible.
        """
        failing = {finding.page for finding in SpecIdCheck().check(tree)}
        documents = [document for document in tree.pages() if document.relative not in failing]
        if failing:
            skipped = sorted(document.relative for document in tree.pages() if document.relative in failing)
            self.notices.append(self.SKIPPED_NOTICE.format(count=len(skipped), pages=", ".join(skipped)))
            self.logger.warning("Skipped %d pages whose IDs check fails.", len(skipped))
        found = CitingPairs(tree, self.values).candidates(documents)
        self.logger.info("Found %d contradiction candidates in %d pages.", len(found), len(documents))
        return found

    def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]:
        """Find the adapter that confirms the candidates.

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

    def confirm(
        self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]
    ) -> List[ContradictionCandidate]:
        """Have the AI coding tool confirm or clear each candidate, when one is set up.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The validated ``harness.yaml``.
            candidates (Sequence[ContradictionCandidate]): The candidates to review.

        Returns:
            List[ContradictionCandidate]: The candidates that were not cleared.
        """
        if not candidates:
            return []
        try:
            adapter = self.adapter_for(config)
        except SEError as error:
            self.logger.warning("The adapter lookup failed with %s.", type(error).__name__)
            self.notices.append(self.UNCONFIRMED_NOTICE.format(count=len(candidates)))
            return list(candidates)
        if adapter is None:
            self.logger.info("No AI tool is set up, so %d candidates stay possible.", len(candidates))
            return list(candidates)
        kept, failed = asyncio.run(self._review_all(config, tree, candidates))
        if failed:
            self.notices.append(self.UNCONFIRMED_NOTICE.format(count=failed))
        return kept

    def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding:
        """Turn one candidate into a clarification finding with its four options.

        Args:
            tree (SpecTree): The parsed specifications.
            candidate (ContradictionCandidate): The candidate.

        Returns:
            ClarificationFinding: The finding, on the first statement, the recommended option first.

        Raises:
            SEContradictionError: If the first page of the candidate is not in the tree.
        """
        status = "Confirmed" if candidate.status == ContradictionStatus.CONFIRMED else "Possible"
        text = self.FINDING.format(
            status=status,
            ids=", ".join(candidate.shared_ids),
            first_page=candidate.first.page,
            first_line=candidate.first.line,
            first_text=candidate.first.text,
            second_page=candidate.second.page,
            second_line=candidate.second.line,
            second_text=candidate.second.text,
        )
        options = [
            ClarificationOption(
                label=self.FIRST_LABEL.format(page=candidate.first.page),
                edit=self._edit(tree, candidate, toward_first=False),
            ),
            ClarificationOption(
                label=self.SECOND_LABEL.format(page=candidate.second.page),
                edit=self._edit(tree, candidate, toward_first=True),
            ),
            ClarificationOption(label=self.BOTH_LABEL),
            ClarificationOption(label=self.NEITHER_LABEL, free=True),
        ]
        document = self._document(tree, candidate.first.page)
        if document is None:
            self.logger.error("The first page of a candidate is not in the tree.")
            raise SEContradictionError("The first page of a candidate is not in the tree.", "Search again.")
        self.logger.debug("Built a finding with %d options.", len(options))
        return self._clarification(document, candidate.first.line, text, options)

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Find the contradictions between the pages and ask which statement holds.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[ClarificationFinding]: One finding per candidate kept, in candidate order.
        """
        self.notices = []
        kept = self.confirm(tree, config, self.candidates(tree))
        findings = [self.finding(tree, candidate) for candidate in kept]
        self.logger.info("Raised %d contradiction questions.", len(findings))
        return findings
