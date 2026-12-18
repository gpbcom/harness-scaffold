from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.rule.budget.config import RuleBudgetConfig
from hscaffold.model.core.config.rule.exception import (
    SERulesConfigInvalidBudget,
    SERulesConfigInvalidHooks,
    SERulesConfigInvalidIdPrefix,
    SERulesConfigInvalidIndexPath,
    SERulesConfigInvalidPagesDir,
    SERulesConfigInvalidRegistryPath,
    SERulesConfigInvalidStatementLinesMax,
)
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig


class RulesConfig(HarnessSection):
    """The ``rules`` section of harness.yaml, which says where the rules of the project are written.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``rules``.
        ID_PREFIX_PATTERN (ClassVar[str]): The pattern of a rule id prefix.
        UNSAFE_PATH (ClassVar[re.Pattern[str]]): Matches an absolute path, a drive letter, a backslash or a ``..``
            segment.
        STATEMENT_LINES_MAX_MIN (ClassVar[int]): The least value of ``statement_lines_max``.
        STATEMENT_LINES_MAX_MAX (ClassVar[int]): The greatest value of ``statement_lines_max``.
        index_path (str): The index of the rules, relative to the repository.
        pages_dir (str): The folder of the rule pages, relative to the repository.
        registry_path (str): The enforcement registry, relative to the repository.
        id_prefix (str): The prefix of a rule id, such as ``RULE`` in ``RULE-1``.
        statement_lines_max (int): The most lines of a rule's statement in the index.
        hooks (RuleHooksConfig): What the hooks do after an edit, under the key ``hooks``.
        budget (RuleBudgetConfig): How many bytes the rules may load, under the key ``budget``.
    """

    SECTION: ClassVar[str] = "rules"
    ID_PREFIX_PATTERN: ClassVar[str] = r"^[A-Z][A-Z0-9]*$"
    UNSAFE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"^/|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")
    STATEMENT_LINES_MAX_MIN: ClassVar[int] = 1
    STATEMENT_LINES_MAX_MAX: ClassVar[int] = 20

    index_path: str = Field(default=".harness/rules/index.md", description="The index of the rules.")
    pages_dir: str = Field(default=".harness/rules/pages", description="The folder of the rule pages.")
    registry_path: str = Field(default=".harness/rules/enforcement.json", description="The enforcement registry.")
    id_prefix: str = Field(default="RULE", description="The prefix of a rule id.")
    statement_lines_max: int = Field(default=3, description="The most lines of a statement in the index.")
    hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig, description="What the hooks do after an edit.")
    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig, description="How many bytes the rules may load.")

    @field_validator("index_path", mode="before")
    def validate_index_path(cls, value: JsonValue) -> JsonValue:
        """Check that the index path is a safe relative path, and give ``None`` the default.

        Args:
            value (JsonValue): The raw index path.

        Returns:
            JsonValue: The stripped path, or the default for ``None``.

        Raises:
            SERulesConfigInvalidIndexPath: If the value is not a safe relative path.
        """
        if value is None:
            return cls.model_fields["index_path"].default
        if isinstance(value, str) and cls.UNSAFE_PATH.search(value.strip()) is None and value.strip():
            return value.strip()
        raise SERulesConfigInvalidIndexPath(
            f"Invalid index-path: {value!r}.",
            "Give a relative path inside the repository, without '..' or backslashes.",
        )

    @field_validator("pages_dir", mode="before")
    def validate_pages_dir(cls, value: JsonValue) -> JsonValue:
        """Check that the pages folder is a safe relative path, and give ``None`` the default.

        Args:
            value (JsonValue): The raw pages folder.

        Returns:
            JsonValue: The stripped path, or the default for ``None``.

        Raises:
            SERulesConfigInvalidPagesDir: If the value is not a safe relative path.
        """
        if value is None:
            return cls.model_fields["pages_dir"].default
        if isinstance(value, str) and cls.UNSAFE_PATH.search(value.strip()) is None and value.strip():
            return value.strip()
        raise SERulesConfigInvalidPagesDir(
            f"Invalid pages-dir: {value!r}.",
            "Give a relative path inside the repository, without '..' or backslashes.",
        )

    @field_validator("registry_path", mode="before")
    def validate_registry_path(cls, value: JsonValue) -> JsonValue:
        """Check that the registry path is a safe relative path, and give ``None`` the default.

        Args:
            value (JsonValue): The raw registry path.

        Returns:
            JsonValue: The stripped path, or the default for ``None``.

        Raises:
            SERulesConfigInvalidRegistryPath: If the value is not a safe relative path.
        """
        if value is None:
            return cls.model_fields["registry_path"].default
        if isinstance(value, str) and cls.UNSAFE_PATH.search(value.strip()) is None and value.strip():
            return value.strip()
        raise SERulesConfigInvalidRegistryPath(
            f"Invalid registry-path: {value!r}.",
            "Give a relative path inside the repository, without '..' or backslashes.",
        )

    @field_validator("id_prefix", mode="before")
    def validate_id_prefix(cls, value: JsonValue) -> JsonValue:
        """Check that the id prefix is upper-case, and give ``None`` the default.

        Args:
            value (JsonValue): The raw id prefix.

        Returns:
            JsonValue: The stripped prefix, or the default for ``None``.

        Raises:
            SERulesConfigInvalidIdPrefix: If the value does not match ``ID_PREFIX_PATTERN``.
        """
        if value is None:
            return cls.model_fields["id_prefix"].default
        if isinstance(value, str) and re.match(cls.ID_PREFIX_PATTERN, value.strip()):
            return value.strip()
        raise SERulesConfigInvalidIdPrefix(
            f"Invalid id-prefix: {value!r}.",
            "Give upper-case letters and digits, starting with a letter, such as RULE.",
        )

    @field_validator("statement_lines_max", mode="before")
    def validate_statement_lines_max(cls, value: JsonValue) -> JsonValue:
        """Check that the statement length is an integer within its bounds, and give ``None`` the default.

        Args:
            value (JsonValue): The raw statement length.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SERulesConfigInvalidStatementLinesMax: If the value is not an integer within its bounds.
        """
        if value is None:
            return cls.model_fields["statement_lines_max"].default
        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and cls.STATEMENT_LINES_MAX_MIN <= value <= cls.STATEMENT_LINES_MAX_MAX
        ):
            return value
        raise SERulesConfigInvalidStatementLinesMax(
            f"Invalid statement-lines-max: {value!r}.",
            f"Give a whole number from {cls.STATEMENT_LINES_MAX_MIN} to {cls.STATEMENT_LINES_MAX_MAX}.",
        )

    @field_validator("hooks", mode="before")
    def validate_hooks(cls, value: Union[JsonValue, RuleHooksConfig]) -> Union[JsonValue, RuleHooksConfig]:
        """Check that the hooks section is a mapping, and give ``None`` the default.

        Args:
            value (Union[JsonValue, RuleHooksConfig]): The raw hooks section.

        Returns:
            Union[JsonValue, RuleHooksConfig]: The mapping, or a default section for ``None``.

        Raises:
            SERulesConfigInvalidHooks: If the value is not a mapping.
        """
        if value is None:
            return RuleHooksConfig()
        if isinstance(value, (dict, RuleHooksConfig)):
            return value
        raise SERulesConfigInvalidHooks(
            f"Invalid hooks: {value!r}.",
            "Give a mapping with the keys format, check and max-fix-rounds.",
        )

    @field_validator("budget", mode="before")
    def validate_budget(cls, value: Union[JsonValue, RuleBudgetConfig]) -> Union[JsonValue, RuleBudgetConfig]:
        """Check that the budget section is a mapping, and give ``None`` the default.

        Args:
            value (Union[JsonValue, RuleBudgetConfig]): The raw budget section.

        Returns:
            Union[JsonValue, RuleBudgetConfig]: The mapping, or a default section for ``None``.

        Raises:
            SERulesConfigInvalidBudget: If the value is not a mapping.
        """
        if value is None:
            return RuleBudgetConfig()
        if isinstance(value, (dict, RuleBudgetConfig)):
            return value
        raise SERulesConfigInvalidBudget(
            f"Invalid budget: {value!r}.",
            "Give a mapping with the keys session-bytes, index-bytes and reason.",
        )
