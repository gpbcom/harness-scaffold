from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.spec.check.structure.structure import StructuralCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecSectionCheck(StructuralCheck):
    """Check that a page keeps the sections of its template, in order and none blank (BR-F4-03).

    Attributes:
        NAME (ClassVar[SpecCheckName]): The name of the check.
        COMMENT (ClassVar[str]): The pattern of an HTML comment.
        HEADING (ClassVar[str]): The pattern of a heading line.
        FENCE (ClassVar[str]): The pattern of a code fence line.
        PREFIX (ClassVar[str]): The pattern of the letters that start an ID.
        templates (Dict[str, List[str]]): The level-two headings of the template of each kind code, in order.
        alternatives (Dict[str, List[List[str]]]): The other headings a page of each kind code may follow.
        heading (DocumentHeading): The comparer of headings by their words.
        logger (Logger): The logger of the check.

    Notes:
        - A page is judged against its template then each alternative, and keeps the findings of the list that
          gives the fewest, the first on a tie.
        - Headings are compared by their words, so an icon on either side changes no finding. A message quotes a page
          heading as the page writes it, and a missing one by its words.
    """

    NAME: ClassVar[SpecCheckName] = SpecCheckName.SECTIONS
    COMMENT: ClassVar[str] = r"<!--.*?-->"
    HEADING: ClassVar[str] = r"^ {0,3}#{1,6}(?:[ \t]|$)"
    FENCE: ClassVar[str] = r"^ {0,3}(?:`{3,}|~{3,})"
    PREFIX: ClassVar[str] = r"^[A-Z]+"

    def __init__(
        self,
        templates: Dict[str, List[str]],
        alternatives: Optional[Dict[str, List[List[str]]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            templates (Dict[str, List[str]]): The level-two headings of the template of each kind code, in order.
            alternatives (Optional[Dict[str, List[List[str]]]]): The other headings a page of each kind code may
                follow, none when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.heading = DocumentHeading()
        self.templates = templates
        self.alternatives: Dict[str, List[List[str]]] = alternatives if alternatives else {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_blank(self, body: str) -> bool:
        """Tell whether a section body holds nothing but blank lines, comments and headings.

        Args:
            body (str): The raw body of the section.

        Returns:
            bool: ``True`` when nothing else is left.
        """
        for line in re.sub(self.COMMENT, "", body, flags=re.DOTALL).split("\n"):
            if re.match(self.FENCE, line):
                return False
            if line.strip() and not re.match(self.HEADING, line):
                return False
        self.logger.debug("A section body holds nothing but blanks, comments and headings.")
        return True

    def _order(self, document: SpecDocument, template: List[str]) -> List[Tuple[int, str]]:
        """Judge the order, the extras, the repeats and the blanks of the sections of a page.

        Args:
            document (SpecDocument): The page.
            template (List[str]): The headings of its template, in order.

        Returns:
            List[Tuple[int, str]]: The line and the message of each breach found at a heading.
        """
        found: List[Tuple[int, str]] = []
        words = [self.heading.words(item) for item in template]
        seen: Dict[str, str] = {}
        highest: Optional[Tuple[int, str]] = None
        for line, heading, body in document.sections():
            key = self.heading.words(heading)
            if key in seen:
                found.append((line, f'"{heading}" appears twice. Keep one.'))
                continue
            seen[key] = heading
            if key not in words:
                found.append((line, f'"{heading}" is not in the template. Remove it, or add it to the template.'))
                continue
            position = words.index(key)
            if highest is not None and highest[0] > position:
                culprit = min(
                    (words.index(other), written)
                    for other, written in seen.items()
                    if other in words and words.index(other) > position
                )[1]
                found.append((line, f'"{heading}" is out of order. Put it before "{culprit}".'))
            if highest is None or position > highest[0]:
                highest = (position, heading)
            if self._is_blank(body):
                found.append((line, f'"{heading}" is blank. Write it, or "None" with a reason.'))
        self.logger.debug("The page %s has %d section breaches at headings.", document.relative, len(found))
        return found

    def _page(self, document: SpecDocument, template: List[str]) -> List[SpecFinding]:
        """Check the sections of one page against its template.

        Args:
            document (SpecDocument): The page.
            template (List[str]): The headings of its template, in order.

        Returns:
            List[SpecFinding]: The findings of the page, in line order.
        """
        found = self._order(document, template)
        present = {self.heading.words(heading) for _, heading, _ in document.sections()}
        for heading in template:
            if self.heading.words(heading) not in present:
                found.append(
                    (
                        document.title_line,
                        f'"{self.heading.words(heading)}" is missing. Add it in the order of the template.',
                    )
                )
        found.sort(key=lambda item: item[0])
        self.logger.debug("The page %s has %d section findings.", document.relative, len(found))
        return [self._finding(document, line, message) for line, message in found]

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, tree: SpecTree) -> List[SpecFinding]:
        """Check the sections of every page of a tree.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecFinding]: One finding per breach, in page then line order.
        """
        findings: List[SpecFinding] = []
        for document in tree.pages():
            spec_id = tree.id_of(document)
            if spec_id is None:
                continue
            kind = tree.kind_of(document)
            if kind is None or kind.code not in self.templates:
                letters = re.match(self.PREFIX, spec_id)
                message = f"No template for its kind {letters.group(0) if letters else spec_id}. "
                findings.append(self._finding(document, document.title_line, message + "Add one, or rename the page."))
                continue
            best = self._page(document, self.templates[kind.code])
            for other in self.alternatives.get(kind.code, []):
                candidate = self._page(document, other)
                if len(candidate) < len(best):
                    best = candidate
            findings.extend(best)
        self.logger.info("Found %d section problems.", len(findings))
        return findings
