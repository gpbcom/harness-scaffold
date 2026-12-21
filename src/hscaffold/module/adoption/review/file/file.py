from __future__ import annotations

# Standard library imports
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Type, cast

# Third-party imports
import yaml
from pydantic import JsonValue
from yaml.nodes import MappingNode, Node, ScalarNode, SequenceNode

# First-party imports
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.review.decision.exception import (
    SEInvalidReviewDecisionException,
    SEReviewDecisionInvalidDecidedBy,
    SEReviewDecisionInvalidEditedStatement,
    SEReviewDecisionInvalidId,
    SEReviewDecisionInvalidStatement,
    SEReviewDecisionInvalidStatus,
)
from hscaffold.module.adoption.review.exception import SEReviewFileError


class ReviewFile:
    """Read and write the review file, ``.hscaffold/adoption/review.yaml`` (UC-F2-06).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the file, below the project root.
        FILE_NAME (ClassVar[str]): The name of the file.
        DECISIONS_KEY (ClassVar[str]): The one top-level key, a list of decisions.
        ENTRY_KEYS (ClassVar[List[str]]): The keys an entry may hold.
        REQUIRED_KEYS (ClassVar[List[str]]): The keys an entry must hold.
        FIELD_BY_ERROR (ClassVar[Dict[Type[SEInvalidReviewDecisionException], str]]): The key each model error is
            about.
        path (Path): The path of the file.
        logger (Logger): Logger instance.

    Notes:
        - ``read`` never changes the file.
        - ``write`` writes a temporary file in the same folder, then replaces the file with it.
    """

    FOLDER: ClassVar[str] = ".hscaffold/adoption"
    FILE_NAME: ClassVar[str] = "review.yaml"
    DECISIONS_KEY: ClassVar[str] = "decisions"
    ENTRY_KEYS: ClassVar[List[str]] = ["id", "statement", "status", "edited-statement", "decided-by"]
    REQUIRED_KEYS: ClassVar[List[str]] = ["id", "statement", "status"]
    FIELD_BY_ERROR: ClassVar[Dict[Type[SEInvalidReviewDecisionException], str]] = {
        SEReviewDecisionInvalidDecidedBy: "decided-by",
        SEReviewDecisionInvalidEditedStatement: "edited-statement",
        SEReviewDecisionInvalidId: "id",
        SEReviewDecisionInvalidStatement: "statement",
        SEReviewDecisionInvalidStatus: "status",
    }

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the file handle.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.path: Path = root / self.FOLDER / self.FILE_NAME
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _error(self, cause: str, action: str) -> SEReviewFileError:
        """Build a review file error.

        Args:
            cause (str): What went wrong.
            action (str): What to do next.

        Returns:
            SEReviewFileError: The error, to raise after it is logged.
        """
        return SEReviewFileError(cause, action)

    def _line(self, node: Node) -> int:
        """Return the 1-based line of a node.

        Args:
            node (Node): The composed node.

        Returns:
            int: The line.
        """
        return int(node.start_mark.line) + 1

    def _value(self, node: Node) -> JsonValue:
        """Construct the plain value of a node.

        Args:
            node (Node): The composed node.

        Returns:
            JsonValue: The value, built the safe way.
        """
        self.logger.debug("Constructing the value of the node at line %d.", self._line(node))
        return cast(JsonValue, yaml.SafeLoader("").construct_object(node, deep=True))

    def _compose(self) -> Optional[Node]:
        """Read the file and compose its YAML nodes.

        Returns:
            Optional[Node]: The root node, or ``None`` for an empty document.

        Raises:
            SEReviewFileError: If the file cannot be read, decoded or parsed.
        """
        try:
            text = self.path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            cause = f"review.yaml cannot be read: {type(error).__name__}."
            self.logger.error("Review file %s: %s", self.path, cause)
            raise self._error(cause, "Check that the file is readable UTF-8 text.") from error
        try:
            return yaml.compose(text, Loader=yaml.SafeLoader)
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            line = int(mark.line) + 1 if mark is not None else 1
            problem = getattr(error, "problem", None) or "invalid YAML"
            cause = f"review.yaml line {line}: {problem}."
            self.logger.error("Review file %s: %s", self.path, cause)
            raise self._error(cause, "Fix the YAML, or delete the file to start the review again.") from error

    def _entries(self, root: Optional[Node]) -> List[Node]:
        """Find the entry nodes below the ``decisions`` key.

        Args:
            root (Optional[Node]): The root node.

        Returns:
            List[Node]: The entry nodes.

        Raises:
            SEReviewFileError: If the top level is no mapping holding a ``decisions`` list.
        """
        line = self._line(root) if root is not None else 1
        action = f'Write a mapping with the one key "{self.DECISIONS_KEY}", a list.'
        cause = f'review.yaml line {line}: the key "{self.DECISIONS_KEY}" is missing.'
        if isinstance(root, MappingNode):
            for key, value in root.value:
                if isinstance(key, ScalarNode) and key.value == self.DECISIONS_KEY:
                    if isinstance(value, SequenceNode):
                        return list(value.value)
                    cause = f'review.yaml line {self._line(key)}: "{self.DECISIONS_KEY}" must be a list.'
        else:
            cause = f'review.yaml line {line}: the top level must be a mapping with "{self.DECISIONS_KEY}".'
        self.logger.error("Review file %s: %s", self.path, cause)
        raise self._error(cause, action)

    def _fields(self, entry: Node) -> Dict[str, JsonValue]:
        """Read the keys of one entry, with the line of each.

        Args:
            entry (Node): The entry node.

        Returns:
            Dict[str, JsonValue]: The raw values by key, and ``"<key>:line"`` by key for their lines.

        Raises:
            SEReviewFileError: If the entry is no mapping, has an unknown key, or lacks a required key.
        """
        line = self._line(entry)
        action = f"Allowed keys: {', '.join(self.ENTRY_KEYS)}."
        if not isinstance(entry, MappingNode):
            cause = f"review.yaml line {line}: an entry must be a mapping."
            self.logger.error("Review file %s: %s", self.path, cause)
            raise self._error(cause, action)
        fields: Dict[str, JsonValue] = {}
        for key, value in entry.value:
            name = key.value if isinstance(key, ScalarNode) else ""
            if name not in self.ENTRY_KEYS:
                cause = f'review.yaml line {self._line(key)}: unknown key "{name}".'
                self.logger.error("Review file %s: %s", self.path, cause)
                raise self._error(cause, action)
            fields[name] = self._value(value)
            fields[f"{name}:line"] = self._line(key)
        for name in self.REQUIRED_KEYS:
            if name not in fields:
                cause = f"review.yaml line {line}: missing {name}."
                self.logger.error("Review file %s: %s", self.path, cause)
                raise self._error(cause, f"Add the {name} key.")
        return fields

    def _decision(self, entry: Node) -> ReviewDecision:
        """Build the decision of one entry.

        Args:
            entry (Node): The entry node.

        Returns:
            ReviewDecision: The decision.

        Raises:
            SEReviewFileError: If the entry is invalid.
        """
        fields = self._fields(entry)
        data = {name: value for name, value in fields.items() if ":" not in name}
        try:
            return ReviewDecision.model_validate(data)
        except SEInvalidReviewDecisionException as error:
            name = self.FIELD_BY_ERROR.get(type(error), "id")
            line = fields.get(f"{name}:line", self._line(entry))
            cause = f"review.yaml line {line}: {error.cause}"
            action = error.action
            if isinstance(error, SEReviewDecisionInvalidStatus):
                cause = f'review.yaml line {line}: unknown status "{fields.get(name)}".'
                action = f"Allowed: {', '.join(status.value for status in DecisionStatus)}."
            self.logger.error("Review file %s: %s", self.path, cause)
            raise self._error(cause, action) from error

    def _temporary(self, text: str) -> Path:
        """Write a text to a temporary file beside the review file.

        Args:
            text (str): The text.

        Returns:
            Path: The temporary file.
        """
        self.logger.debug("Writing a temporary file beside %s.", self.path)
        descriptor, name = tempfile.mkstemp(dir=self.path.parent, prefix=".review-", suffix=".tmp")
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        return Path(name)

    ############################
    # Publicly Exposed Methods #
    ############################

    def exists(self) -> bool:
        """Tell whether the review file exists.

        Returns:
            bool: ``True`` when it does.
        """
        return self.path.is_file()

    def read(self) -> List[ReviewDecision]:
        """Read the decisions of the review file, without ever changing it.

        Returns:
            List[ReviewDecision]: The decisions, in file order, empty when the file is missing.

        Raises:
            SEReviewFileError: If the file is unreadable or invalid.
        """
        if not self.exists():
            self.logger.debug("No review file at %s.", self.path)
            return []
        decisions: List[ReviewDecision] = []
        seen: Set[str] = set()
        for entry in self._entries(self._compose()):
            decision = self._decision(entry)
            if decision.id in seen:
                cause = f'review.yaml line {self._line(entry)}: duplicate id "{decision.id}".'
                self.logger.error("Review file %s: %s", self.path, cause)
                raise self._error(cause, "Keep one entry for each id.")
            seen.add(decision.id)
            decisions.append(decision)
        self.logger.info("Read %d decisions from %s.", len(decisions), self.path)
        return decisions

    def write(self, decisions: Sequence[ReviewDecision]) -> None:
        """Write the decisions, sorted by id, replacing the file atomically.

        Args:
            decisions (Sequence[ReviewDecision]): The decisions.

        Raises:
            SEReviewFileError: If the file cannot be written.
        """
        entries = [
            decision.model_dump(mode="json", by_alias=True, exclude_none=True)
            for decision in sorted(decisions, key=lambda decision: decision.id)
        ]
        text = yaml.safe_dump(
            {self.DECISIONS_KEY: entries}, sort_keys=False, allow_unicode=True, default_flow_style=False, width=10000
        )
        temporary: Optional[Path] = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self._temporary(text)
            os.replace(temporary, self.path)
        except OSError as error:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            cause = f"review.yaml cannot be written: {type(error).__name__}."
            self.logger.error("Review file %s: %s", self.path, cause)
            raise self._error(cause, "Check the folder is writable.") from error
        self.logger.info("Wrote %d decisions to %s.", len(entries), self.path)
