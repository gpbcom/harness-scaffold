from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class PlanFileGlobs:
    """The one reading of the ``files`` entries of a plan, brace groups expanded (REQ-T06-10).

    Attributes:
        GLOB_CHARACTERS (str): The characters that make an entry a glob.
        ANY_FOLDERS (str): The segment that matches zero or more whole segments.
        logger (Logger): Logger instance.

    Notes:
        - It is pure: no file and no git is read, and nothing raises.
        - It is mirrored in JavaScript by the routing of ``ticket-run.js``.
    """

    GLOB_CHARACTERS: ClassVar[str] = "*?"
    ANY_FOLDERS: ClassVar[str] = "**"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Store the logger.

        Args:
            logger (Optional[Logger]): Logger to use, or one named after this module.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _group_end(self, text: str, start: int) -> int:
        """Find the ``}`` that closes the ``{`` at ``start``.

        Args:
            text (str): The entry.
            start (int): The index of a ``{``.

        Returns:
            int: The index of the matching ``}``, or -1 when there is none.

        Notes:
            - Runs for every event: the outcome is logged by ``expand``.
        """
        depth = 0
        for index in range(start, len(text)):
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
                if depth == 0:
                    return index
        return -1

    def _alternatives(self, body: str) -> List[str]:
        """Split the body of a group on its top-level commas.

        Args:
            body (str): The text between the braces.

        Returns:
            List[str]: The alternatives, or one item when the body holds no top-level comma.

        Notes:
            - Runs for every event: the outcome is logged by ``expand``.
        """
        parts: List[str] = []
        depth = 0
        current = ""
        for character in body:
            if character == "{":
                depth += 1
            elif character == "}":
                depth -= 1
            if character == "," and depth == 0:
                parts.append(current)
                current = ""
            else:
                current += character
        parts.append(current)
        return parts

    def _expand_text(self, text: str) -> List[str]:
        """Expand the first brace group of a text, then the groups that remain.

        Args:
            text (str): The entry, already trimmed.

        Returns:
            List[str]: The expanded forms, with duplicates.

        Notes:
            - Runs for every event: the outcome is logged by ``expand``.
        """
        start = text.find("{")
        while start != -1:
            end = self._group_end(text, start)
            if end != -1:
                alternatives = self._alternatives(text[start + 1 : end])
                if len(alternatives) > 1:
                    forms: List[str] = []
                    for alternative in alternatives:
                        forms.extend(self._expand_text(text[:start] + alternative + text[end + 1 :]))
                    return forms
            start = text.find("{", start + 1)
        return [text]

    def _segment_matches(self, pattern: str, segment: str) -> bool:
        """Tell whether one pattern segment matches one path segment.

        Args:
            pattern (str): A segment of a glob.
            segment (str): A segment of a path.

        Returns:
            bool: True when ``*`` as any run, ``?`` as one character and every other character as itself match.

        Notes:
            - Runs for every event: the outcome is logged by ``covers``.
        """
        regex = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in pattern)
        return re.fullmatch(regex, segment) is not None

    def _segments_match(self, patterns: List[str], segments: List[str]) -> bool:
        """Tell whether the pattern segments match all the path segments.

        Args:
            patterns (List[str]): The segments of a glob.
            segments (List[str]): The segments of a path.

        Returns:
            bool: True when they match, ``**`` taking zero or more whole segments.

        Notes:
            - Runs for every event: the outcome is logged by ``covers``.
        """
        if not patterns:
            return not segments
        if patterns[0] == self.ANY_FOLDERS:
            return any(self._segments_match(patterns[1:], segments[skip:]) for skip in range(len(segments) + 1))
        if not segments:
            return False
        return self._segment_matches(patterns[0], segments[0]) and self._segments_match(patterns[1:], segments[1:])

    def _form_covers(self, form: str, path: str) -> bool:
        """Tell whether one expanded form covers a path.

        Args:
            form (str): One form of an expanded entry.
            path (str): The cleaned path.

        Returns:
            bool: True when the form is the path, a folder above it, or a glob matching either.

        Notes:
            - Runs for every event: the outcome is logged by ``covers``.
        """
        base = form.rstrip("/")
        if not base:
            return False
        if not any(character in form for character in self.GLOB_CHARACTERS):
            return path == base or path.startswith(base + "/")
        patterns = base.split("/")
        segments = path.split("/")
        return any(self._segments_match(patterns, segments[:count]) for count in range(1, len(segments) + 1))

    def _clean_path(self, path: str) -> str:
        """Trim a path, and remove its leading ``./`` and its trailing ``/``.

        Args:
            path (str): The path.

        Returns:
            str: The cleaned path.

        Notes:
            - Runs for every event: the outcome is logged by ``covers``.
        """
        cleaned = path.strip()
        if cleaned.startswith("./"):
            cleaned = cleaned[2:]
        return cleaned.rstrip("/")

    ############################
    # Publicly Exposed Methods #
    ############################

    def expand(self, entry: str) -> List[str]:
        """Expand the brace groups of a ``files`` entry.

        Args:
            entry (str): The entry of a task's ``files``.

        Returns:
            List[str]: The forms in reading order, without duplicates.

        Notes:
            - A ``{`` with no matching ``}``, and a group with no comma, are kept as written.
        """
        text = entry.strip()
        if text.startswith("./"):
            text = text[2:]
        forms: List[str] = []
        for form in self._expand_text(text):
            if form not in forms:
                forms.append(form)
        self.logger.debug("Expanded %r into %d forms.", entry, len(forms))
        return forms

    def covers(self, entry: str, path: str) -> bool:
        """Tell whether an entry covers a path.

        Args:
            entry (str): The entry of a task's ``files``.
            path (str): The path of a file.

        Returns:
            bool: True when one expanded form of the entry is the path, a folder above it, or a glob matching either.
        """
        cleaned = self._clean_path(path)
        if not cleaned:
            self.logger.debug("An empty path is covered by no entry.")
            return False
        result = any(self._form_covers(form, cleaned) for form in self.expand(entry))
        self.logger.debug("Entry %r covers %r: %s.", entry, cleaned, result)
        return result

    def owners(self, tasks: List[JsonTypes.Object], path: str) -> List[str]:
        """List the tasks whose files cover a path.

        Args:
            tasks (List[JsonTypes.Object]): The tasks of the plan, in its order.
            path (str): The path of a file.

        Returns:
            List[str]: The id of each owning task, once each.
        """
        found: List[str] = []
        for task in tasks:
            files = task.get("files")
            if not isinstance(files, list):
                continue
            if any(isinstance(item, str) and self.covers(item, path) for item in files):
                found.append(str(task["id"]))
        self.logger.debug("Path %r has %d owners.", path, len(found))
        return found
