from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.reports.lessons.lessons_page import LessonsPage
from bootstrap_harness.reports.lessons.models.enums import LessonStatus
from bootstrap_harness.reports.lessons.models.exceptions import SELessonsPageUnreadable
from bootstrap_harness.reports.lessons.models.lesson import Lesson


class LessonsChecker:
    """Checks the harness's lessons page and the lessons the harness cites (TKT-22).

    Attributes:
        PAGE (str): The lessons page, relative to the root.
        ENFORCEMENT (str): The enforcers of every rule, relative to the root.
        RULE_PAGE (str): A rule's page, relative to the root, with ``{number}``.
        CITING (Tuple[str, ...]): The tracked paths whose text may cite a lesson.
        CITATION (re.Pattern[str]): A lesson cited by its ID.
        root (Path): The root of the repository.
        page (LessonsPage): Reads the page.
        logger (Logger): Logger instance.

    Notes:
        - A page fails when it is not in the shape ``lessons.py`` writes, when a closed lesson lacks its proof, or
          when the harness cites a lesson the page does not hold (the runner agent cited a lesson that only
          existed in the harness this one was copied from).
        - **A closed lesson's proof is the TKT-22 trio**: a fix, a test file that exists, and a rule whose page
          exists and whose enforcers in ``enforcement.json`` list that test.
    """

    PAGE: ClassVar[str] = "docs/tickets/LESSONS.md"
    ENFORCEMENT: ClassVar[str] = ".claude/rules/enforcement.json"
    RULE_PAGE: ClassVar[str] = "docs/harness/rules/tkt-{number}.md"
    CITING: ClassVar[Tuple[str, ...]] = (".claude", "docs/harness", "AGENT.md", "CLAUDE.md")
    CITATION: ClassVar[re.Pattern[str]] = re.compile(r"\bL-(\d{2,})\b")

    def __init__(self, root: Path, page: Optional[LessonsPage] = None, logger: Optional[Logger] = None) -> None:
        """Create the checker.

        Args:
            root (Path): The root of the repository.
            page (Optional[LessonsPage]): Reads the page. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.page = page if page else LessonsPage(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _enforced_tests(self) -> Dict[str, Set[str]]:
        """Read the tests each rule lists among its enforcers.

        Returns:
            Dict[str, Set[str]]: The test paths of each rule, by rule ID, none when the file is missing.
        """
        path = self.root / self.ENFORCEMENT
        if not path.is_file():
            self.logger.warning("No %s: no rule lists a test.", self.ENFORCEMENT)
            return {}
        rules = json.loads(path.read_text(encoding="utf-8")).get("rules", {})
        return {
            rule: {str(entry.get("path", "")) for entry in entries if entry.get("kind") == "test"}
            for rule, entries in rules.items()
        }

    def _citing_files(self) -> List[Path]:
        """List the tracked files that may cite a lesson.

        Returns:
            List[Path]: The files, the page itself left out.
        """
        result = subprocess.run(
            ["git", "-C", str(self.root), "ls-files", "-z", "--", *self.CITING],
            capture_output=True,
            text=True,
            check=False,
        )
        names = [name for name in result.stdout.split("\0") if name and name != self.PAGE]
        self.logger.debug("%d files may cite a lesson.", len(names))
        return [self.root / name for name in names]

    def _citations(self, known: Set[int]) -> List[str]:
        """Find the lessons the harness cites that the page does not hold.

        Args:
            known (Set[int]): The numbers of the page's lessons.

        Returns:
            List[str]: One line per file and unknown lesson.
        """
        problems: List[str] = []
        for path in self._citing_files():
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                self.logger.debug("Skipped %s: not text.", path)
                continue
            unknown = sorted({int(number) for number in self.CITATION.findall(text)} - known)
            for number in unknown:
                problems.append(
                    f"{path.relative_to(self.root)} cites L-{number:02d}, which {self.PAGE} does not hold. "  # noqa: E501
                    f"Record it with lessons.py add, or cite the lesson that holds it."
                )
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def proof_problems(self, lesson: Lesson) -> List[str]:
        """Return what a closed lesson lacks of its proof: the fix, the test and the rule that lists it.

        Args:
            lesson (Lesson): The lesson.

        Returns:
            List[str]: One line per missing piece, none when the lesson is not closed or is proven.
        """
        if lesson.status != LessonStatus.CLOSED:
            return []
        problems: List[str] = []
        if not lesson.fix:
            problems.append(f"{lesson.ident} is closed without a fix.")
        if not lesson.tests:
            problems.append(f"{lesson.ident} is closed without a test that fails without its fix.")
        if not lesson.rules:
            problems.append(f"{lesson.ident} is closed without the rule that lists its test.")
        enforced = self._enforced_tests()
        for rule in lesson.rules:
            if not (self.root / self.RULE_PAGE.format(number=rule.split("-")[1])).is_file():
                problems.append(f"{lesson.ident} names {rule}, which has no page.")
        for test in lesson.tests:
            if not (self.root / test).is_file():
                problems.append(f"{lesson.ident} names the test {test}, which does not exist.")
            elif lesson.rules and not any(test in enforced.get(rule, set()) for rule in lesson.rules):
                problems.append(
                    f"{lesson.ident}: no rule of {', '.join(lesson.rules)} lists {test} in {self.ENFORCEMENT}. "  # noqa: E501
                    f"Add it to the rule's enforcers (TKT-22)."
                )
        if problems:
            self.logger.warning("%s is closed without its full proof.", lesson.ident)
        return problems

    def check(self) -> List[str]:
        """Check the page and the lessons the harness cites.

        Returns:
            List[str]: One line per problem, none when the page is in its shape, every closed lesson is proven and
            every cited lesson is on the page.
        """
        path = self.root / self.PAGE
        if not path.is_file():
            self.logger.warning("No lessons page.")
            return [f"{self.PAGE} is missing. Record the first lesson with lessons.py add."]
        text = path.read_text(encoding="utf-8")
        try:
            lessons = self.page.parse(text)
        except SELessonsPageUnreadable as error:
            self.logger.warning("The lessons page cannot be read.")
            return [f"{self.PAGE}: {error}"]
        problems: List[str] = []
        undated = [lesson.ident for lesson in lessons if not lesson.date]
        if undated:
            problems.append(f"{self.PAGE}: the summary has no row for {', '.join(undated)}.")
        elif self.page.render(lessons) != text:
            problems.append(f"{self.PAGE} is not in the shape lessons.py writes. Run lessons.py format.")
        for lesson in lessons:
            problems += self.proof_problems(lesson)
        problems += self._citations({lesson.number for lesson in lessons})
        self.logger.info("Checked %d lessons: %d problems.", len(lessons), len(problems))
        return problems
