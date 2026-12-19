from __future__ import annotations

# Standard library imports
import re
from typing import List, Sequence

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.pack.backlog.exception import SERuleBacklogInvalidFiles, SERuleBacklogInvalidRule


class RuleBacklog(BaseModel):
    """The files that already break one rule, which the rule tolerates.

    Attributes:
        rule (str): The rule's id.
        files (List[str]): The project-relative POSIX paths of the files, sorted and unique.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rule: str = Field(description="The rule's id.")
    files: List[str] = Field(default_factory=list, description="The project-relative paths of the files.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("rule", mode="before")
    def validate_rule(cls, value: JsonValue) -> str:
        """Check that ``rule`` is a rule id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped rule id.

        Raises:
            SERuleBacklogInvalidRule: If the value is no string or does not match the id pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if re.fullmatch(RuleEntry.ID_PATTERN, text) is None:
            raise SERuleBacklogInvalidRule(f"Invalid rule: {value!r}.", f"Must match {RuleEntry.ID_PATTERN}.")
        return text

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` are relative paths, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The paths with slashes, sorted and unique.

        Raises:
            SERuleBacklogInvalidFiles: If the value is no list or a path is blank, absolute or leaves the project.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleBacklogInvalidFiles(f"Invalid files: {value!r}.", "Must be a list of paths.")
        paths: List[str] = []
        for item in value:
            path = item.strip().replace("\\", "/") if isinstance(item, str) else ""
            if not path or path.startswith("/") or re.match(r"^[A-Za-z]:", path) is not None or ".." in path.split("/"):
                raise SERuleBacklogInvalidFiles(
                    f"Invalid file: {item!r}.", "Must be a path relative to the project, without '..'."
                )
            paths.append(path)
        return sorted(set(paths))

    def shrunk(self, breaking: Sequence[str]) -> RuleBacklog:
        """Return a copy that keeps only the files that still break the rule.

        Args:
            breaking (Sequence[str]): The files that break the rule now.

        Returns:
            RuleBacklog: A copy with the files that are also in ``breaking``.
        """
        still = set(breaking)
        return RuleBacklog(rule=self.rule, files=[path for path in self.files if path in still])

    def new_breaks(self, breaking: Sequence[str]) -> List[str]:
        """Return the files that break the rule and are not in the backlog.

        Args:
            breaking (Sequence[str]): The files that break the rule now.

        Returns:
            List[str]: The files outside the backlog, sorted.
        """
        known = set(self.files)
        return sorted({path for path in breaking if path not in known})
