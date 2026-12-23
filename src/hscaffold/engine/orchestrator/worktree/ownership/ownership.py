from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Mapping, Optional, Sequence


class FileOwnership:
    """The one reading of a plan's ``files`` entries, shared by the ownership gate and the integration (REQ-T06-10).

    Attributes:
        GLOB_CHARS (ClassVar[str]): The characters that make a path segment a glob.
        entries (Dict[str, List[str]]): Each task id, in plan order, with its normalised entries.
        logger (Logger): The logger of the class.

    Notes:
        - Paths are relative POSIX paths from the repository root, and are compared case-folded.
        - **A brace group without a comma, or with unbalanced braces, stays literal.**
    """

    GLOB_CHARS: ClassVar[str] = "*?["

    def __init__(self, entries: Mapping[str, Sequence[str]], logger: Optional[Logger] = None) -> None:
        """Create the reading of the entries of a plan.

        Args:
            entries (Mapping[str, Sequence[str]]): The entries of each task id, in plan order.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.entries: Dict[str, List[str]] = {}
        for task_id, task_entries in entries.items():
            normalised = [self.normalise(entry) for entry in task_entries]
            self.entries[task_id] = [entry for entry in normalised if entry]

    ############################
    # Internal Helpers Methods #
    ############################

    def _group_end(self, text: str, start: int) -> int:
        """Find the brace that closes the group opened at a position.

        Args:
            text (str): The pattern.
            start (int): The position of the opening brace.

        Returns:
            int: The position of the closing brace, or -1 when the braces are unbalanced.
        """
        depth = 0
        for index in range(start, len(text)):
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
                if depth == 0:
                    return index
        self.logger.debug("Unbalanced brace at %d of %s.", start, text)
        return -1

    def _alternatives(self, body: str) -> List[str]:
        """Split the body of a brace group on its top-level commas.

        Args:
            body (str): The text between the braces.

        Returns:
            List[str]: The alternatives, one only when the group holds no top-level comma.
        """
        parts: List[str] = []
        depth = 0
        current = ""
        for char in body:
            if char == "," and depth == 0:
                parts.append(current)
                current = ""
                continue
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
            current += char
        parts.append(current)
        self.logger.debug("Split a brace group into %d alternatives.", len(parts))
        return parts

    def _expand_text(self, text: str) -> List[str]:
        """Expand every brace group of an already normalised text.

        Args:
            text (str): The normalised pattern.

        Returns:
            List[str]: The expansions in written order, duplicates included.
        """
        for start, char in enumerate(text):
            if char != "{":
                continue
            end = self._group_end(text, start)
            if end < 0:
                continue
            alternatives = self._alternatives(text[start + 1 : end])
            if len(alternatives) < 2:
                continue
            expanded: List[str] = []
            for alternative in alternatives:
                expanded.extend(self._expand_text(text[:start] + alternative + text[end + 1 :]))
            self.logger.debug("Expanded a brace group of %s into %d patterns.", text, len(expanded))
            return expanded
        return [text]

    def _class_end(self, text: str, start: int) -> int:
        """Find the bracket that closes the character class opened at a position.

        Args:
            text (str): The glob.
            start (int): The position of the opening bracket.

        Returns:
            int: The position of the closing bracket, or -1 when the class is not closed.
        """
        index = start + 1
        if index < len(text) and text[index] == "!":
            index += 1
        if index < len(text) and text[index] == "]":
            index += 1
        end = text.find("]", index)
        self.logger.debug("Class opened at %d of %s closes at %d.", start, text, end)
        return end

    def _regex(self, glob: str) -> re.Pattern[str]:
        """Translate a glob to a regular expression.

        Args:
            glob (str): The case-folded glob.

        Returns:
            re.Pattern[str]: The expression, to be matched against the whole path.
        """
        out = ""
        index = 0
        while index < len(glob):
            char = glob[index]
            if char == "*":
                whole = (index == 0 or glob[index - 1] == "/") and glob.startswith("**", index)
                after = glob[index + 2 : index + 3]
                if whole and after == "/":
                    out += "(?:.*/)?"
                    index += 3
                elif whole and after == "":
                    out += ".*"
                    index += 2
                else:
                    out += "[^/]*"
                    index += 1
                    while index < len(glob) and glob[index] == "*":
                        index += 1
            elif char == "?":
                out += "[^/]"
                index += 1
            elif char == "[" and self._class_end(glob, index) > 0:
                end = self._class_end(glob, index)
                body = glob[index + 1 : end].replace("\\", "\\\\")
                if body.startswith("!"):
                    body = "^" + body[1:]
                out += "[" + body + "]"
                index = end + 1
            else:
                out += re.escape(char)
                index += 1
        self.logger.debug("Translated glob %s to %s.", glob, out)
        return re.compile(out)

    def _literal_segments(self, expansion: str) -> List[str]:
        """List the leading segments of an expansion that hold no glob character.

        Args:
            expansion (str): One brace expansion of an entry.

        Returns:
            List[str]: The case-folded segments before the first glob one.
        """
        segments: List[str] = []
        for segment in expansion.casefold().split("/"):
            if any(char in segment for char in self.GLOB_CHARS):
                break
            segments.append(segment)
        self.logger.debug("Literal part of %s is %d segments.", expansion, len(segments))
        return segments

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalise(self, path: str) -> str:
        """Clean a path or a pattern, keeping its case.

        Args:
            path (str): The path or pattern as written.

        Returns:
            str: The path with ``/`` separators, no surrounding spaces, no leading ``./`` and no trailing ``/``.
        """
        cleaned = path.replace("\\", "/").strip()
        while cleaned.startswith("./"):
            cleaned = cleaned[2:]
        cleaned = cleaned.rstrip("/")
        self.logger.debug("Normalised %s to %s.", path, cleaned)
        return cleaned

    def expand(self, pattern: str) -> List[str]:
        """Expand every brace group of a pattern.

        Args:
            pattern (str): The pattern.

        Returns:
            List[str]: The normalised expansions in written order, duplicates dropped.
        """
        expansions = self._expand_text(self.normalise(pattern))
        unique = list(dict.fromkeys(expansions))
        self.logger.debug("Expanded %s to %d patterns.", pattern, len(unique))
        return unique

    def matches(self, pattern: str, path: str) -> bool:
        """Tell whether a pattern covers a path.

        Args:
            pattern (str): The pattern, possibly with braces and globs.
            path (str): The relative POSIX path.

        Returns:
            bool: True when an expansion equals the path, is a folder above it, or matches it as a glob.
        """
        target = self.normalise(path).casefold()
        for expansion in self.expand(pattern):
            folded = expansion.casefold()
            if folded == target or target.startswith(folded + "/"):
                return True
            if self._regex(folded).fullmatch(target):
                return True
        self.logger.debug("Pattern %s does not cover %s.", pattern, path)
        return False

    def owners(self, path: str) -> List[str]:
        """List the tasks with an entry that matches a path.

        Args:
            path (str): The relative POSIX path.

        Returns:
            List[str]: The task ids, in plan order.
        """
        found = [task_id for task_id, entries in self.entries.items() if any(self.matches(e, path) for e in entries)]
        self.logger.debug("Path %s has %d owners.", path, len(found))
        return found

    def owner(self, path: str) -> Optional[str]:
        """Find the first task that owns a path.

        Args:
            path (str): The relative POSIX path.

        Returns:
            Optional[str]: The task id, ``None`` when no entry matches.
        """
        found = self.owners(path)
        self.logger.debug("Path %s is owned by %s.", path, found[0] if found else None)
        return found[0] if found else None

    def owns(self, task_id: str, path: str) -> bool:
        """Tell whether a task has an entry that matches a path.

        Args:
            task_id (str): The task id.
            path (str): The relative POSIX path.

        Returns:
            bool: True when an entry of that task matches, False for an unknown task.
        """
        return any(self.matches(entry, path) for entry in self.entries.get(task_id, []))

    def closest(self, path: str) -> Optional[str]:
        """Find the task whose entries are the closest to a path.

        Args:
            path (str): The relative POSIX path.

        Returns:
            Optional[str]: The owner when there is one, else the task sharing the most leading folders with the
                path, ``None`` when none shares a folder or two tasks tie.
        """
        owner = self.owner(path)
        if owner is not None:
            return owner
        folders = self.normalise(path).casefold().split("/")[:-1]
        best: Dict[str, int] = {}
        for task_id, entries in self.entries.items():
            for entry in entries:
                for expansion in self.expand(entry):
                    shared = 0
                    for literal, folder in zip(self._literal_segments(expansion), folders, strict=False):
                        if literal != folder:
                            break
                        shared += 1
                    best[task_id] = max(best.get(task_id, 0), shared)
        top = max(best.values(), default=0)
        leaders = [task_id for task_id, shared in best.items() if shared == top]
        if top < 1 or len(leaders) != 1:
            self.logger.debug("No single closest task for %s.", path)
            return None
        return leaders[0]
