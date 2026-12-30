from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Pattern, Set, Tuple

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.module.rule.icon.icon import PageIconCheck
from hscaffold.module.rule.lesson.page.page import LessonPageFile
from hscaffold.module.rule.lesson.proof.proof import LessonProof


class LessonCheck:
    """The check of the lessons page and of the lessons the harness cites (REQ-T07-12).

    Attributes:
        CITATION (ClassVar[Pattern[str]]): Matches the citation of a lesson, its number in the first group.
        CITING_FOLDERS (ClassVar[Tuple[str, ...]]): The names of the folders whose Markdown files cite lessons.
        SKIPPED_FOLDERS (ClassVar[FrozenSet[str]]): The names of the folders of tools, dependencies and builds,
            never walked in search of the Markdown files that cite lessons.
        root (Path): The folder of the project.
        page (LessonPageFile): The reader of the lessons page.
        proof (LessonProof): The check of the proof of a closed lesson.
        icons (PageIconCheck): The check of the icons of the headings.
        text (TextFile): The reader of the files.
        logger (Logger): The logger of the class.

    Notes:
        - It reads only and never writes.
        - **No text of a file is ever logged**, only paths and counts.
        - It walks the project's files itself and never enters a skipped folder, so it needs no Git.
        - A folder directly below a citing folder is a skill or an agent of that name, so it is always walked,
          ``build`` or ``dist`` included.
    """

    CITATION: ClassVar[Pattern[str]] = re.compile(r"\bL-(\d+)\b")
    CITING_FOLDERS: ClassVar[Tuple[str, ...]] = ("skills", "agents")
    SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset(
        {".git", ".venv", "venv", "node_modules", "site-packages", "dist", "build", "__pycache__"}
    )

    def __init__(
        self,
        root: Path,
        page: Optional[LessonPageFile] = None,
        proof: Optional[LessonProof] = None,
        icons: Optional[PageIconCheck] = None,
        text: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            root (Path): The folder of the project.
            page (Optional[LessonPageFile]): The reader of the lessons page, a new one by default.
            proof (Optional[LessonProof]): The check of the proofs, one of ``root`` by default.
            icons (Optional[PageIconCheck]): The check of the icons, a new one by default.
            text (Optional[TextFile]): The reader of the files, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.page = page if page else LessonPageFile()
        self.proof = proof if proof else LessonProof(root)
        self.icons = icons if icons else PageIconCheck()
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _page_findings(self, text: str, settings: RulesConfig) -> List[RuleFinding]:
        """Report the faults of the lessons page: its shape, its icons and the proof of its closed lessons.

        Args:
            text (str): The page.
            settings (RulesConfig): The settings of the rules.

        Returns:
            List[RuleFinding]: The findings. No proof is judged on a page that cannot be read.

        Raises:
            SERuleRegistryUnreadableError: If the registry exists and cannot be read.
        """
        file = settings.lessons_file
        findings = self.page.findings(text, file)
        lessons = [] if findings else self.page.parse(text)
        if not findings and self.page.render(lessons) != text:
            findings.append(RuleFinding(kind=FindingKind.LESSON_PAGE_RESHAPED, file=file))
        findings.extend(self.icons.findings(text, file))
        for lesson in lessons:
            findings.extend(self.proof.problems(lesson, settings))
        self.logger.debug("Found %d faults in the page %s.", len(findings), file)
        return findings

    def _documents(self) -> List[Path]:
        """List the Markdown files of the project that are below a citing folder.

        Returns:
            List[Path]: The files. No skipped folder is entered.
        """
        documents: List[Path] = []
        for current, folders, names in os.walk(self.root):
            parts = Path(current).relative_to(self.root).parts
            if not parts or parts[-1] not in self.CITING_FOLDERS:
                folders[:] = [name for name in folders if name not in self.SKIPPED_FOLDERS]
            if set(self.CITING_FOLDERS).intersection(parts):
                documents.extend(Path(current, name) for name in names if name.endswith(".md"))
        self.logger.debug("Found %d Markdown files below the citing folders.", len(documents))
        return documents

    def _citing_files(self, settings: RulesConfig) -> List[Tuple[str, Path]]:
        """List the files of the harness that may cite a lesson.

        Args:
            settings (RulesConfig): The settings of the rules.

        Returns:
            List[Tuple[str, Path]]: The relative POSIX path and the path of each file, sorted by the former.

        Notes:
            - The lessons page and everything below ``.git`` are left out.
        """
        candidates: Set[Path] = {self.root / settings.index_path}
        candidates.update((self.root / settings.pages_dir).rglob("*"))
        candidates.update(self._documents())
        candidates.discard(self.root / settings.lessons_file)
        files = sorted(
            (path.relative_to(self.root).as_posix(), path)
            for path in candidates
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
        )
        self.logger.debug("Found %d files that may cite a lesson.", len(files))
        return files

    def _cited(self, path: Path) -> Dict[int, int]:
        """Read the lesson numbers that a file cites.

        Args:
            path (Path): The file.

        Returns:
            Dict[int, int]: The first line citing each number, in the order of those lines. A file that is not UTF-8
                text cites none.

        Raises:
            SETextFileUnreadable: If the file cannot be read.
        """
        try:
            text = self.text.read(path)
        except SETextFileUnreadable as error:
            if not isinstance(error.__cause__, UnicodeDecodeError):
                self.logger.error("Cannot search %s for citations.", path)
                raise
            self.logger.debug("Skipped %s, which is not UTF-8 text.", path)
            return {}
        cited: Dict[int, int] = {}
        for line, content in enumerate(text.split("\n"), start=1):
            for number in self.CITATION.findall(content):
                cited.setdefault(int(number), line)
        self.logger.debug("Found %d lessons cited by %s.", len(cited), path)
        return cited

    def _citation_findings(self, held: Set[int], settings: RulesConfig) -> List[RuleFinding]:
        """Report each lesson that the harness cites and the page does not hold.

        Args:
            held (Set[int]): The numbers of the lessons of the page.
            settings (RulesConfig): The settings of the rules.

        Returns:
            List[RuleFinding]: One finding for each such number and file, in the order of the files.

        Raises:
            SETextFileUnreadable: If a file cannot be read.
        """
        findings = [
            RuleFinding(kind=FindingKind.LESSON_CITATION_UNKNOWN, file=file, subject=f"L-{number:02d}", line=line)
            for file, path in self._citing_files(settings)
            for number, line in self._cited(path).items()
            if number not in held
        ]
        self.logger.debug("Found %d citations of an unknown lesson.", len(findings))
        return findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, settings: RulesConfig) -> List[RuleFinding]:
        """Report the faults of the lessons page, then the citations of lessons it does not hold.

        Args:
            settings (RulesConfig): The settings of the rules.

        Returns:
            List[RuleFinding]: The findings, none for a project with no lessons page and no citation.

        Raises:
            SERuleRegistryUnreadableError: If the registry exists and cannot be read.
            SETextFileUnreadable: If the lessons page or a citing file cannot be read.
        """
        findings: List[RuleFinding] = []
        held: Set[int] = set()
        path = self.root / settings.lessons_file
        if path.is_file():
            text = self.text.read(path)
            findings.extend(self._page_findings(text, settings))
            held.update(self.page.numbers(text))
        else:
            self.logger.debug("There is no lessons page at %s.", settings.lessons_file)
        findings.extend(self._citation_findings(held, settings))
        self.logger.info("Found %d faults in the lessons and their citations.", len(findings))
        return findings
