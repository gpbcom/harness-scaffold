from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple
from urllib.parse import unquote

# First-party imports
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict


class DocumentLinkCheck:
    """Check that every link of a ticket's review, explanation and implementation documents resolves (TKT-14).

    Attributes:
        NAME (ClassVar[str]): The name of the check.
        DOCUMENTS (ClassVar[Tuple[str, ...]]): The documents checked, in the order of their failures.
        CODE (ClassVar[str]): The pattern of a fenced code block, an HTML comment or an inline code span.
        LINK (ClassVar[str]): The pattern of the target of an inline link or an image, with its title.
        SCHEME (ClassVar[str]): The pattern of the start of a target that has a scheme.
        LINES (ClassVar[str]): The pattern of a fragment that names a line or a range of lines.
        NOT_BREAK (ClassVar[str]): The pattern of a character that is no line break.
        root (Path): The folder of the project, which no link may leave.
        logger (Logger): The logger of the check.
    """

    NAME: ClassVar[str] = "documents"
    DOCUMENTS: ClassVar[Tuple[str, ...]] = ("REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md")
    CODE: ClassVar[str] = (
        r"(?ms)^ {0,3}(?P<fence>`{3,}(?=[^`\n]*$)|~{3,})[^\n]*$.*?"
        r"(?:^ {0,3}(?P=fence)(?:(?<=`)`*|(?<=~)~*)[ \t\r]*$|\Z)"
        r"|<!--.*?-->"
        r"|(?<!`)(?P<tick>`+)(?!`)[^\n]+?(?<!`)(?P=tick)(?!`)"
    )
    LINK: ClassVar[str] = (
        r"\]\(\s*(?:<(?P<angle>[^<>\n]*)>|(?P<bare>(?:[^\s()<]|\((?:[^\s()]|\([^\s()]*\))*\))*))"
        r"(?:\s+(?:\"[^\"\n]*\"|'[^'\n]*'))?\s*\)"
    )
    SCHEME: ClassVar[str] = r"^[A-Za-z][A-Za-z0-9+.\-]+:"
    LINES: ClassVar[str] = r"^L(?P<first>\d+)(?:-L(?P<last>\d+))?$"
    NOT_BREAK: ClassVar[str] = r"[^\r\n]"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            root (Path): The folder of the project.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _blank(self, found: re.Match[str]) -> str:
        """Replace a match by spaces, keeping its line breaks.

        Args:
            found (re.Match[str]): The match.

        Returns:
            str: The spaces, as long as the match.

        Notes:
            - Runs for every event: ``broken`` logs what it finds in the text that is left.
        """
        return re.sub(self.NOT_BREAK, " ", found.group(0))

    def _holds_lines(self, file: Path, fragment: str) -> bool:
        """Tell whether a file holds the lines a fragment names.

        Args:
            file (Path): The resolved target.
            fragment (str): The fragment of the link, without its ``#``.

        Returns:
            bool: ``True`` for a fragment that names no line, or when the file holds every line it names.
        """
        named = re.match(self.LINES, fragment)
        if named is None:
            self.logger.debug("The fragment %s of %s names no line, so it is not checked.", fragment, file)
            return True
        first = int(named.group("first"))
        last = int(named.group("last") or first)
        try:
            count = len(file.read_bytes().splitlines())
        except OSError as error:
            self.logger.warning("The file %s cannot be read: %s.", file, type(error).__name__)
            return False
        self.logger.debug("The file %s holds %d lines.", file, count)
        return min(first, last) >= 1 and max(first, last) <= count

    def _resolves(self, target: str, document: Path) -> bool:
        """Tell whether a target resolves from a document.

        Args:
            target (str): The target, without its angle brackets and its title.
            document (Path): The document that holds the link.

        Returns:
            bool: ``True`` for a target that is not checked, or one whose file or folder exists inside the root and
                holds the lines named.
        """
        if target.startswith("#") or re.match(self.SCHEME, target):
            self.logger.debug("Left the target %s of %s alone.", target, document.name)
            return True
        written, _, fragment = target.partition("#")
        if not written:
            self.logger.debug("A link of %s names no file.", document.name)
            return False
        try:
            resolved = (document.parent / unquote(written)).resolve()
            found = resolved.is_relative_to(self.root.resolve()) and resolved.exists()
        except (OSError, ValueError) as error:
            self.logger.warning("The target %s cannot be resolved: %s.", target, type(error).__name__)
            return False
        self.logger.debug("The target %s of %s was found: %s.", target, document.name, found)
        return found and self._holds_lines(resolved, fragment)

    def _failures(self, document: Path) -> List[DoneFailure]:
        """Read one document and list its broken links.

        Args:
            document (Path): The document, which exists.

        Returns:
            List[DoneFailure]: The broken links, or one failure when the document cannot be read as UTF-8.
        """
        try:
            text = document.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("The document %s cannot be read: %s.", document, type(error).__name__)
            file = document.relative_to(self.root).as_posix()
            return [DoneFailure(file=file, message="The document cannot be read as UTF-8.")]
        self.logger.debug("Read the document %s.", document)
        return self.broken(text, document)

    ############################
    # Publicly Exposed Methods #
    ############################

    def broken(self, text: str, document: Path) -> List[DoneFailure]:
        """List the links of a text that do not resolve from a document.

        Args:
            text (str): The text of the document.
            document (Path): The file of the document below the root, which need not exist.

        Returns:
            List[DoneFailure]: One failure per broken link or image, in the order of the text.

        Notes:
            - Code blocks, inline code and HTML comments hold no link.
            - Nothing is ever fetched: a target with a scheme is left alone.
        """
        prose = re.sub(self.CODE, self._blank, text)
        file = document.relative_to(self.root).as_posix()
        failures: List[DoneFailure] = []
        for link in re.finditer(self.LINK, prose):
            target = link.group("angle") if link.group("angle") is not None else link.group("bare")
            if not self._resolves(target, document):
                line = prose.count("\n", 0, link.start()) + 1
                failures.append(DoneFailure(file=file, line=line, message=f"The link {target} does not resolve."))
        self.logger.debug("Found %d broken links in %s.", len(failures), file)
        return failures

    def verdict(self, folder: Path) -> Optional[DoneVerdict]:
        """Judge the documents of a ticket.

        Args:
            folder (Path): The folder of the ticket, below the root.

        Returns:
            Optional[DoneVerdict]: The verdict of the check, or ``None`` when the folder holds none of the documents.
        """
        documents = [folder / name for name in self.DOCUMENTS if (folder / name).exists()]
        if not documents:
            self.logger.debug("The folder %s holds no document to check.", folder)
            return None
        failures = [failure for document in documents for failure in self._failures(document)]
        status = DoneStatus.FAILED if failures else DoneStatus.PASSED
        self.logger.info("Checked the links of %d documents: %d broken.", len(documents), len(failures))
        return DoneVerdict(name=self.NAME, status=status, exit_code=1 if failures else 0, failures=failures)
