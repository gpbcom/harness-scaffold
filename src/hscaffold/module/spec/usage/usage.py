from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.check.structure.reference.id import SpecIdCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.graph.graph import CitationGraph
from hscaffold.module.spec.usage.name.name import PageName
from hscaffold.module.spec.usage.scope.scope import OutOfScope


class UsageCheck(SemanticCheck):
    """The semantic check that finds the personas and entities nothing uses (UC-F4-12, BR-F4-13).

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        CHECKED_KINDS (ClassVar[Tuple[str, ...]]): The kind codes of the persona and entity pages.
        USER_KINDS (ClassVar[Tuple[str, ...]]): The kind codes of the pages whose citation is a use.
        USE_CASE_KIND (ClassVar[str]): The kind code of a use case.
        FINDING (ClassVar[str]): The template of the finding.
        CITE_LABEL (ClassVar[str]): The label of the option that cites the page where it is used.
        REMOVE_LABEL (ClassVar[str]): The label of the option that removes the page.
        KEEP_LABEL (ClassVar[str]): The label of the option that keeps the page as it is.
        SKIPPED_NOTICE (ClassVar[str]): The template of the notice for the pages left out.
        notices (List[str]): The warnings of the last run, one line each.
        logger (Logger): The logger of the check.

    Notes:
        - **The check asks and never writes a page** (BR-F4-08).
        - The refusal of an unclear persona or entity (D58) is decided by ``spec check``, not here.
        - It logs counts only, never the text of a page.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.USAGE
    CHECKED_KINDS: ClassVar[Tuple[str, ...]] = ("u", "e")
    USER_KINDS: ClassVar[Tuple[str, ...]] = ("uc", "br")
    USE_CASE_KIND: ClassVar[str] = "uc"
    FINDING: ClassVar[str] = "{id} {name} is cited by no use case and no business rule."
    CITE_LABEL: ClassVar[str] = "Cite it where it is used"
    REMOVE_LABEL: ClassVar[str] = "Remove its page"
    KEEP_LABEL: ClassVar[str] = "Keep it as it is"
    SKIPPED_NOTICE: ClassVar[str] = "The usage check skipped {count} pages whose IDs check fails: {pages}."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def unused(self, tree: SpecTree) -> List[SpecDocument]:
        """List the persona and entity pages that no use case and no business rule cites.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecDocument]: The unused pages, sorted by relative path, empty when there is no use case page.

        Notes:
            - The pages marked out of scope are left out.
            - The persona and entity pages whose IDs check fails are left out, and named in one notice.
        """
        graph = CitationGraph(tree)
        if not graph.of_kind(self.USE_CASE_KIND):
            self.logger.info("No use case page yet, so no page is judged.")
            return []
        excluded = OutOfScope(tree, graph).ids()
        failing = {finding.page for finding in SpecIdCheck().check(tree)}
        judged = [
            document
            for code in self.CHECKED_KINDS
            for document in graph.of_kind(code)
            if tree.id_of(document) not in excluded
        ]
        skipped = sorted(document.relative for document in judged if document.relative in failing)
        if skipped:
            self.notices.append(self.SKIPPED_NOTICE.format(count=len(skipped), pages=", ".join(skipped)))
            self.logger.warning("Skipped %d pages whose IDs check fails.", len(skipped))
        found = [
            document
            for document in judged
            if document.relative not in failing and not graph.citers(tree.id_of(document) or "", self.USER_KINDS)
        ]
        self.logger.info("Found %d unused pages among %d.", len(found), len(judged))
        return sorted(found, key=lambda document: document.relative)

    def finding(self, document: SpecDocument, tree: SpecTree) -> ClarificationFinding:
        """Turn one unused page into a clarification finding with its three options.

        Args:
            document (SpecDocument): The unused page.
            tree (SpecTree): The parsed specifications.

        Returns:
            ClarificationFinding: The finding, on the title line of the page.
        """
        text = self.FINDING.format(id=tree.id_of(document), name=PageName(tree).of(document))
        options = [
            ClarificationOption(label=self.CITE_LABEL),
            ClarificationOption(label=self.REMOVE_LABEL),
            ClarificationOption(label=self.KEEP_LABEL),
        ]
        self.logger.debug("Built a finding with %d options.", len(options))
        return self._clarification(document, document.title_line, text, options)

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Ask one question about each persona and entity that nothing uses.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[ClarificationFinding]: One finding per unused page, sorted by relative path.
        """
        self.notices = []
        findings = [self.finding(document, tree) for document in self.unused(tree)]
        self.logger.info("Raised %d usage questions.", len(findings))
        return findings
