from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.path_reference import PathReference


class PlanPathReferences:
    """The reading of the repository paths a task of a ``PLAN.md`` cites in its texts, as the plan means them (TKT-3).

    Attributes:
        FIELDS (Tuple[str, ...]): The fields of a task whose texts cite paths.
        TOKEN (re.Pattern[str]): One word of a text that may be a path.
        PLACEHOLDER (re.Pattern[str]): What makes a word a pattern rather than a path: a placeholder, a glob, a brace
            list, a variable or a parent folder.
        LINE_SUFFIX (re.Pattern[str]): A line number or range after a path (``a.py:12``, ``a.py:12-20``).
        TRAILING (str): The punctuation a sentence leaves after a path.
        TICKET (re.Pattern[str]): A ticket ID, such as ``T1.06``.
        CLAUSE_BREAK (re.Pattern[str]): What ends a clause around a path.
        FOLDER_OPTION (re.Pattern[str]): A command option, just before a path, that names a folder.
        LINK_OPENING (str): What opens the target of a Markdown link, just before a path.
        ASIDE (re.Pattern[str]): A word that sets the path aside: it is not meant to exist (``no longer``,
            ``delete``), or it is an example (``e.g.``, ``fixture``, ``such as``).
        DEFAULT_VALUE (re.Pattern[str]): What ends the text just before a path that is a value: an assignment in
            code (``= "``, ``= '``, or the same with an escaped quote) or a default (``Default coverage folder: ``).
        ASIDE_AFTER (re.Pattern[str]): A word after a path that says it was moved away (``X moved to Y``).
        QUOTES (str): The quotes that open and close a string in code.
        LISTED_BEFORE (re.Pattern[str]): What precedes a quoted string that a collection in code holds: its opening
            bracket, then the quoted strings before it, each followed by a comma.
        LISTED_AFTER (re.Pattern[str]): What follows a quoted string that a collection in code holds: the quoted
            strings after it, each after a comma, then its closing bracket.
        LISTED_WINDOW (int): How many characters on each side of a quoted string its collection may span.
        INCLUDE_MARK (str): What opens an include line's target in an instruction file (``@docs/rules.md``).
        LAYOUT_ASSIGNMENT (re.Pattern[str]): A constant of code assigned one quoted folder name
            (``FOLDER = "docs"``, ``FOLDER: ClassVar[str] = "docs"``): the folder of a layout the code reads.
        PARAGRAPH_BREAK (re.Pattern[str]): A blank line, which ends a paragraph of a text.
        INLINE_LIST (re.Pattern[str]): An inline list of code values: backticked items separated by commas.
        INLINE_ITEM (re.Pattern[str]): One backticked item of an inline list.
        INLINE_LIST_ITEMS_MIN (int): How many items an inline list holds at least to be read as a test's inputs.
        MADE_UP (re.Pattern[str]): A folder or file name that marks a made-up path (``x``, ``a.py``, ``newlib``,
            ``T9.99``).
        WINDOW (int): How many characters on each side of a path its clause may span.
        ATTRIBUTION_GAP (int): How many characters, without a comma, may separate a ticket from the path it built.
        logger (Logger): Logger instance.

    Notes:
        - **Only a path that starts at the repository root is read** (its first folder is one of ``roots``), so that
          a module path (``api/v1``), a ratio or a pair of words (``read/write``) is never taken for a stale path.
        - A word with a placeholder (``backend/<service>/``), a glob, a brace list (``api/{runs,audit}/``), a URL or
          an absolute path names no single file of the tree, and is left out.
        - A path in a clause that says it is gone, deleted or never there (``backend/services/ no longer exists``) is
          left out: the plan does not read it as existing. So is an example (``e.g. backend/x/a.py``, a fixture), which
          a test builds in a temporary folder, and a path the clause says was moved away (``X moved to Y``); a path
          to move (``Move X to Y``) must still be there.
        - A path given as a value is left out, whether assigned in code (``folder: str = "docs/harness/x"``) or named
          as a default (``Default folder: docs/harness/x``): a default value of the product's configuration names a
          folder of the project the product runs in, never a path of this repository.
        - A path that another ticket's ID closely precedes (``In T1.06's backend/...``, ``T1.06 built backend/...``)
          is attributed to that ticket: the plan reads it as built by a prerequisite. A ticket further away
          (``T1.04's reusable workflow with that prompt, backend/...``) speaks of something else.
        - A path that is the target of a Markdown link (``[UC-F4-10](docs/specs/...)``) is marked ``linked``: the
          plan cites it as a page, so it is never read as the data of a test's fixtures.
        - A path that is one of several quoted strings of a collection in code
          (``SPECIFICATION_FOLDERS = ("docs/specs", "docs/specifications", "specs")``) is marked ``listed``: the
          collection names candidates the product looks for in a project it reads, not paths of this repository. A
          quoted string alone (``open("docs/x.md")``, ``("docs/x.md")``) is not.
        - A path written right after an ``@`` (``See @docs/rules.md.``, ``@./docs/style.md``) is marked ``included``,
          and so is the same path written bare in the same text (``gives `docs/rules.md` ``): the text speaks of the
          target of an include line of an instruction file, which the product parses. A path the text never writes
          after an ``@`` is not.
        - A path whose first folder the same paragraph assigned before it to a constant of code, as one quoted name
          (``class BmadReader: FOLDER = "docs"; marker: docs/prd.md is a file``), is marked ``layout``: the code reads
          that folder in a project, so the paths under it are the files of that project's layout. A paragraph ends at
          a blank line, so a page cited in another paragraph (``Specifications: ... (docs/specs/...)``) is not.
        - A path that is a whole item of an inline list of at least ``INLINE_LIST_ITEMS_MIN`` backticked values, one
          of which names no folder (``these are not: `graphify.py`, `src/graphify/x.py`, `docs/.graphify-notes.md` ``),
          is marked ``enumerated``: such a list mixes bare names with paths, as the inputs a test feeds a function do,
          while a list of files to read names each by its path.
    """

    FIELDS: ClassVar[Tuple[str, ...]] = ("brief", "interface", "done_when")
    TOKEN: ClassVar[re.Pattern[str]] = re.compile(r"[^\s`'\"()\[\],;|]+")
    PLACEHOLDER: ClassVar[re.Pattern[str]] = re.compile(r"[<>{}*?$=\\]|\.\.")
    LINE_SUFFIX: ClassVar[re.Pattern[str]] = re.compile(r"(?::\d+(?:-\d+)?)+$")
    TRAILING: ClassVar[str] = ".:!?"
    TICKET: ClassVar[re.Pattern[str]] = re.compile(r"\bT\d{1,2}\.\d{2}\b")
    CLAUSE_BREAK: ClassVar[re.Pattern[str]] = re.compile(r"[.;:]\s|\n|[()]")
    FOLDER_OPTION: ClassVar[re.Pattern[str]] = re.compile(r"--(?:folder|dir|directory)[ =]$")
    LINK_OPENING: ClassVar[str] = "]("
    ASIDE: ClassVar[re.Pattern[str]] = re.compile(
        r"\b(?:no|not|never|nor|without|removed?|removes|deleted?|deletes|gone|longer|instead|rather|obsolete|stale"
        r"|retired|e\.g|examples?|fixtures?|samples?|scenario|temporary|throwaway|fake|dummy|hypothetical"
        r"|stand-in|such as)\b",
        re.IGNORECASE,
    )
    DEFAULT_VALUE: ClassVar[re.Pattern[str]] = re.compile(
        r"(?:=\s*\\?[\"']|\bdefaults?\b[\w ]{0,40}:\s*)$", re.IGNORECASE
    )
    ASIDE_AFTER: ClassVar[re.Pattern[str]] = re.compile(r"\b(?:moved|renamed|became|becomes)\b", re.IGNORECASE)
    QUOTES: ClassVar[str] = "\"'"
    LISTED_BEFORE: ClassVar[re.Pattern[str]] = re.compile(r"[(\[{]\s*((?:([\"'])[^\"'\n]*\2\s*,\s*)*)$")
    LISTED_AFTER: ClassVar[re.Pattern[str]] = re.compile(r"^((?:\s*,\s*([\"'])[^\"'\n]*\2)*)\s*,?\s*[)\]}]")
    LISTED_WINDOW: ClassVar[int] = 400
    INCLUDE_MARK: ClassVar[str] = "@"
    LAYOUT_ASSIGNMENT: ClassVar[re.Pattern[str]] = re.compile(
        r"\b[A-Z][A-Z0-9_]*\s*(?::[^=\n]*)?=\s*\\?([\"'])([\w.-]+)\\?\1"
    )
    PARAGRAPH_BREAK: ClassVar[re.Pattern[str]] = re.compile(r"\n[ \t]*\n")
    INLINE_LIST: ClassVar[re.Pattern[str]] = re.compile(r"`[^`\n]+`(?:\s*,\s*(?:(?:and|or)\s+)?`[^`\n]+`)+")
    INLINE_ITEM: ClassVar[re.Pattern[str]] = re.compile(r"`([^`\n]+)`")
    INLINE_LIST_ITEMS_MIN: ClassVar[int] = 3
    MADE_UP: ClassVar[re.Pattern[str]] = re.compile(
        r"^(?:[abxyz]|foo|bar|baz|sub|new\w*|[abxyz]\.\w+|test_[abxyz]\.\w+)$|9\.99|f99", re.IGNORECASE
    )
    WINDOW: ClassVar[int] = 60
    ATTRIBUTION_GAP: ClassVar[int] = 30

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reading of the paths.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _texts(self, value: JsonTypes.Value) -> List[str]:
        """Return every text a field holds: the field itself, or each string of a list or a mapping.

        Args:
            value (JsonTypes.Value): The value of the field, as the json block holds it.

        Returns:
            List[str]: The texts, in order.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        if isinstance(value, str):
            return [value]
        if isinstance(value, list):
            return [text for item in value for text in self._texts(item)]
        if isinstance(value, dict):
            return [text for item in value.values() for text in self._texts(item)]
        return []

    def _clean(self, word: str) -> Optional[str]:
        """Return the path a word names, without its anchor, line number, test name, punctuation or trailing slash.

        Args:
            word (str): One word of a text.

        Returns:
            Optional[str]: The path, or ``None`` when the word names no single path of the tree, or a made-up one.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        if "/" not in word or "://" in word or word.startswith(("/", "~", "www.")) or self.PLACEHOLDER.search(word):
            return None
        value = word[2:] if word.startswith("./") else word
        value = self.LINE_SUFFIX.sub("", value.split("#", 1)[0].split("::", 1)[0].rstrip(self.TRAILING))
        value = value.rstrip(self.TRAILING).rstrip("/")
        if not value or any(self.MADE_UP.search(part) for part in value.split("/")):
            return None
        return value

    def _clause(self, text: str, start: int, end: int) -> Tuple[str, str]:
        """Return the clause around a path: what comes before it and what comes after it, within ``WINDOW``.

        Args:
            text (str): The text.
            start (int): Where the path starts.
            end (int): Where the path ends.

        Returns:
            Tuple[str, str]: The text before the path and the text after it, in the same clause.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        before = text[max(0, start - self.WINDOW) : start]
        breaks = list(self.CLAUSE_BREAK.finditer(before))
        if breaks:
            before = before[breaks[-1].end() :]
        after = text[end : end + self.WINDOW]
        found = self.CLAUSE_BREAK.search(after)
        if found:
            after = after[: found.start()]
        return before, after

    def _attributed_to(self, before: str, ticket: str) -> Optional[str]:
        """Return the other ticket that closely precedes a path in its clause, or ``None``.

        Args:
            before (str): The clause before the path.
            ticket (str): The plan's own ticket, which a path is never attributed to.

        Returns:
            Optional[str]: The ticket the text says built the path.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        found = [match for match in self.TICKET.finditer(before) if match.group(0) != ticket]
        if not found:
            return None
        gap = before[found[-1].end() :]
        return found[-1].group(0) if len(gap) <= self.ATTRIBUTION_GAP and "," not in gap else None

    def _listed(self, text: str, start: int, end: int) -> bool:
        """Tell whether a path is one of several quoted strings of a collection in code (``("docs/a", "docs/b")``).

        Args:
            text (str): The text.
            start (int): Where the path starts, just after its opening quote when it has one.
            end (int): Where the path ends, just before its closing quote when it has one.

        Returns:
            bool: ``True`` when the same quote closes it, a bracket opens and closes the quoted strings around it,
            separated by commas, and at least one other quoted string sits beside it.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        if start == 0 or text[start - 1] not in self.QUOTES or text[end : end + 1] != text[start - 1]:
            return False
        before = self.LISTED_BEFORE.search(text[max(0, start - 1 - self.LISTED_WINDOW) : start - 1])
        after = self.LISTED_AFTER.match(text[end + 1 : end + 1 + self.LISTED_WINDOW])
        return bool(before and after and (before.group(1) or after.group(1)))

    def _include_targets(self, text: str) -> Set[str]:
        """Return the paths a text writes right after an ``@``, as include lines of an instruction file name them.

        Args:
            text (str): The text.

        Returns:
            Set[str]: The paths, cleaned as ``_clean`` cleans them.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        targets = {
            self._clean(match.group(0)[len(self.INCLUDE_MARK) :])
            for match in self.TOKEN.finditer(text)
            if match.group(0).startswith(self.INCLUDE_MARK)
        }
        return {target for target in targets if target is not None}

    def _layout_folders(self, text: str, start: int) -> Set[str]:
        """Return the folder names that constants of code are assigned in a paragraph before a path.

        Args:
            text (str): The text.
            start (int): Where the path starts.

        Returns:
            Set[str]: The quoted folder names assigned between the start of the path's paragraph and the path.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        breaks = [found.end() for found in self.PARAGRAPH_BREAK.finditer(text, 0, start)]
        paragraph = text[breaks[-1] if breaks else 0 : start]
        return {found.group(2) for found in self.LAYOUT_ASSIGNMENT.finditer(paragraph)}

    def _enumerated_items(self, text: str) -> Set[Tuple[int, int]]:
        """Return where the items of each inline list of code values that holds a bare name start and end.

        Args:
            text (str): The text.

        Returns:
            Set[Tuple[int, int]]: The start and the end of each item, inside its backticks, of every list of at least
            ``INLINE_LIST_ITEMS_MIN`` items one of which names no folder.

        Notes:
            - Runs for every event: its outcome is logged by ``references``.
        """
        spans: Set[Tuple[int, int]] = set()
        for found in self.INLINE_LIST.finditer(text):
            items = list(self.INLINE_ITEM.finditer(text, found.start(), found.end()))
            bare = any("/" not in item.group(1) and "\\" not in item.group(1) for item in items)
            if len(items) >= self.INLINE_LIST_ITEMS_MIN and bare:
                spans |= {(item.start(1), item.end(1)) for item in items}
        return spans

    ############################
    # Publicly Exposed Methods #
    ############################

    def references(self, task: JsonTypes.Object, ticket: str, roots: Set[str]) -> List[PathReference]:
        """Return the paths of the repository a task cites as existing, each reading of a path once.

        Args:
            task (JsonTypes.Object): The task, as the json block holds it.
            ticket (str): The plan's own ticket, which a path is never attributed to.
            roots (Set[str]): The first folders (or files) of the repository root a path may start with.

        Returns:
            List[PathReference]: The paths, in the order of the fields and of the texts.
        """
        found: List[PathReference] = []
        for field in self.FIELDS:
            for text in self._texts(task.get(field)):
                targets = self._include_targets(text)
                items = self._enumerated_items(text)
                for match in self.TOKEN.finditer(text):
                    word = match.group(0)
                    marked = word.startswith(self.INCLUDE_MARK)
                    path = self._clean(word[len(self.INCLUDE_MARK) :] if marked else word)
                    if path is None or path.split("/", 1)[0] not in roots:
                        continue
                    before, after = self._clause(text, match.start(), match.end())
                    if self.ASIDE.search(f"{before} {after}") or self.ASIDE_AFTER.search(after):
                        continue
                    if self.DEFAULT_VALUE.search(text[max(0, match.start() - self.WINDOW) : match.start()]):
                        continue
                    folder = bool(self.FOLDER_OPTION.search(text[max(0, match.start() - 16) : match.start()]))
                    linked = text[max(0, match.start() - len(self.LINK_OPENING)) : match.start()] == self.LINK_OPENING
                    listed = self._listed(text, match.start(), match.end())
                    attributed = self._attributed_to(before, ticket)
                    included = marked or path in targets
                    layout = path.split("/", 1)[0] in self._layout_folders(text, match.start())
                    enumerated = (match.start(), match.end()) in items
                    reference = PathReference(
                        path, field, attributed, folder, linked, listed, included, layout, enumerated
                    )
                    if reference not in found:
                        found.append(reference)
        self.logger.debug("Task %s cites %d paths of the repository.", task.get("id", "?"), len(found))
        return found
