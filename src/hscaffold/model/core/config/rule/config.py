from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    ValidationError,
    field_validator,
    model_serializer,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.rule.budget.config import RuleBudgetConfig
from hscaffold.model.core.config.rule.efficiency.config import RuleEfficiencyConfig
from hscaffold.model.core.config.rule.exception import (
    SERulesConfigInvalidBudget,
    SERulesConfigInvalidDir,
    SERulesConfigInvalidHooks,
    SERulesConfigInvalidIdPrefix,
    SERulesConfigInvalidIndexPath,
    SERulesConfigInvalidLessonsFile,
    SERulesConfigInvalidPacks,
    SERulesConfigInvalidPagesDir,
    SERulesConfigInvalidRegistryPath,
    SERulesConfigInvalidStartSeverity,
    SERulesConfigInvalidStatementLinesMax,
)
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.enums import RuleSeverity
from hscaffold.model.module.rule.pack.pack import RulePack


class RulesConfig(HarnessSection):
    """The ``rules`` section of harness.yaml, which says where the rules of the project are written.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``rules``.
        ID_PREFIX_PATTERN (ClassVar[str]): The pattern of a rule id prefix.
        UNSAFE_PATH (ClassVar[re.Pattern[str]]): Matches an absolute path, a drive letter, a backslash or a ``..``
            segment.
        DIR_DEFAULT (ClassVar[str]): The folder of the rules when ``dir`` is not set.
        STATEMENT_LINES_MAX_MIN (ClassVar[int]): The least value of ``statement_lines_max``.
        STATEMENT_LINES_MAX_MAX (ClassVar[int]): The greatest value of ``statement_lines_max``.
        index_path (str): The index of the rules, relative to the repository.
        pages_dir (str): The folder of the rule pages, relative to the repository.
        registry_path (str): The enforcement registry, relative to the repository.
        id_prefix (str): The prefix of a rule id, such as ``RULE`` in ``RULE-1``.
        lessons_file (str): The lessons page, relative to the repository, under the key ``lessons-file``.
        statement_lines_max (int): The most lines of a rule's statement in the index.
        hooks (RuleHooksConfig): What the hooks do after an edit, under the key ``hooks``.
        budget (RuleBudgetConfig): How many bytes the rules may load, under the key ``budget``.
        packs (Optional[List[RulePack]]): The rule packs the project uses, under the key ``packs``, or ``None``.
        dir (Optional[str]): The folder of the rules, under the key ``dir``, or ``None``.
        start_severity (Optional[RuleSeverity]): The severity a new rule starts with, under the key
            ``start-severity``, or ``None``.
        efficiency (Optional[RuleEfficiencyConfig]): The efficiency report section, under the key ``efficiency``,
            or ``None``.
    """

    SECTION: ClassVar[str] = "rules"
    ID_PREFIX_PATTERN: ClassVar[str] = r"^[A-Z][A-Z0-9]*$"
    UNSAFE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"^/|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")
    DIR_DEFAULT: ClassVar[str] = ".harness/rules"
    STATEMENT_LINES_MAX_MIN: ClassVar[int] = 1
    STATEMENT_LINES_MAX_MAX: ClassVar[int] = 20

    index_path: str = Field(default=".harness/rules/index.md", description="The index of the rules.")
    pages_dir: str = Field(default=".harness/rules/pages", description="The folder of the rule pages.")
    registry_path: str = Field(default=".harness/rules/enforcement.json", description="The enforcement registry.")
    id_prefix: str = Field(default="RULE", description="The prefix of a rule id.")
    lessons_file: str = Field(default="docs/tickets/LESSONS.md", description="The lessons page.")
    statement_lines_max: int = Field(default=3, description="The most lines of a statement in the index.")
    hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig, description="What the hooks do after an edit.")
    budget: RuleBudgetConfig = Field(default_factory=RuleBudgetConfig, description="How many bytes the rules may load.")

    packs: Optional[List[RulePack]] = Field(default=None, description="The rule packs the project uses.")
    dir: Optional[str] = Field(default=None, description="The folder of the rules.")
    start_severity: Optional[RuleSeverity] = Field(default=None, description="The severity a new rule starts with.")
    efficiency: Optional[RuleEfficiencyConfig] = Field(default=None, description="The efficiency report section.")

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

    @field_validator("lessons_file", mode="before")
    def validate_lessons_file(cls, value: JsonValue) -> JsonValue:
        """Check that the lessons page is a safe relative path, and give ``None`` the default.

        Args:
            value (JsonValue): The raw path of the lessons page.

        Returns:
            JsonValue: The stripped path, or the default for ``None``.

        Raises:
            SERulesConfigInvalidLessonsFile: If the value is not a safe relative path.
        """
        if value is None:
            return cls.model_fields["lessons_file"].default
        if isinstance(value, str) and cls.UNSAFE_PATH.search(value.strip()) is None and value.strip():
            return value.strip()
        raise SERulesConfigInvalidLessonsFile(
            f"Invalid lessons-file: {value!r}.",
            "Give a relative path inside the repository, without '..' or backslashes.",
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

    @field_validator("packs", mode="before")
    def validate_packs(cls, value: Union[JsonValue, List[RulePack]]) -> Union[JsonValue, List[RulePack]]:
        """Check that the packs are valid and have distinct names, ``None`` staying ``None``.

        Args:
            value (Union[JsonValue, List[RulePack]]): The raw packs.

        Returns:
            Union[JsonValue, List[RulePack]]: ``None``, or the list of packs.

        Raises:
            SERulesConfigInvalidPacks: If the value is not a list, a pack is invalid or two packs share a name.
        """
        if value is None:
            return None
        if not isinstance(value, list):
            raise SERulesConfigInvalidPacks(
                f"Invalid packs: {value!r}.",
                "Give a list of packs, each with a name, a version and a source.",
            )
        packs: List[RulePack] = []
        for item in value:
            try:
                packs.append(item if isinstance(item, RulePack) else RulePack.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERulesConfigInvalidPacks(
                    f"Invalid pack: {item!r}.",
                    "Give a name, a version and a source, with rules and off entries that hold a rule and a reason.",
                ) from error
        names = [pack.name for pack in packs]
        if len(set(names)) != len(names):
            raise SERulesConfigInvalidPacks(f"Invalid packs: {names!r}.", "Give each pack once, under its own name.")
        return packs

    @field_validator("dir", mode="before")
    def validate_dir(cls, value: JsonValue) -> JsonValue:
        """Check that the folder is a safe relative path, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw folder.

        Returns:
            JsonValue: ``None``, or the stripped path.

        Raises:
            SERulesConfigInvalidDir: If the value is not a safe relative path.
        """
        if value is None:
            return None
        if isinstance(value, str) and cls.UNSAFE_PATH.search(value.strip()) is None and value.strip():
            return value.strip()
        raise SERulesConfigInvalidDir(
            f"Invalid dir: {value!r}.",
            "Give a relative path inside the repository, without '..' or backslashes.",
        )

    @field_validator("start_severity", mode="before")
    def validate_start_severity(cls, value: Union[JsonValue, RuleSeverity]) -> Union[JsonValue, RuleSeverity]:
        """Check that the starting severity is ``warning`` or ``error``, ``None`` staying ``None``.

        Args:
            value (Union[JsonValue, RuleSeverity]): The raw severity.

        Returns:
            Union[JsonValue, RuleSeverity]: ``None``, or the severity.

        Raises:
            SERulesConfigInvalidStartSeverity: If the value is neither ``warning`` nor ``error``.
        """
        if value is None:
            return None
        if isinstance(value, str) and value in {severity.value for severity in RuleSeverity}:
            return RuleSeverity(value)
        raise SERulesConfigInvalidStartSeverity(
            f"Invalid start-severity: {value!r}.",
            "Give warning or error.",
        )

    @field_validator("efficiency", mode="before")
    def validate_efficiency(
        cls, value: Union[JsonValue, RuleEfficiencyConfig]
    ) -> Union[JsonValue, RuleEfficiencyConfig]:
        """Keep the efficiency section as given, for the section to validate, ``None`` staying ``None``.

        Args:
            value (Union[JsonValue, RuleEfficiencyConfig]): The raw efficiency section.

        Returns:
            Union[JsonValue, RuleEfficiencyConfig]: The value, unchanged.
        """
        return value

    @model_serializer(mode="wrap")
    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the section, leaving out each optional key while it is ``None``.

        Args:
            handler (Callable): The default serialiser.

        Returns:
            Dict[str, JsonValue]: The dump, without the unset ``packs``, ``dir``, ``start-severity`` and
                ``efficiency`` keys.
        """
        data = handler(self)
        unset = [name for name in ("packs", "dir", "start_severity", "efficiency") if getattr(self, name) is None]
        return {key: item for key, item in data.items() if key.replace("-", "_") not in unset}

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def rules_dir(self) -> str:
        """Return the folder of the rules.

        Returns:
            str: ``dir``, or ``DIR_DEFAULT``.
        """
        return self.dir if self.dir is not None else self.DIR_DEFAULT

    @property
    def starting_severity(self) -> RuleSeverity:
        """Return the severity a new rule starts with.

        Returns:
            RuleSeverity: ``start_severity``, or ``RuleSeverity.WARNING``.
        """
        return self.start_severity if self.start_severity is not None else RuleSeverity.WARNING

    @property
    def requires_efficiency_report(self) -> bool:
        """Say whether the next phase waits for the efficiency report of the one before.

        Returns:
            bool: ``efficiency.required_before_next_phase``, or ``True`` when there is no ``efficiency`` section.
        """
        return self.efficiency is None or self.efficiency.required_before_next_phase

    def pack(self, name: str) -> Optional[RulePack]:
        """Find a pack by its name.

        Args:
            name (str): The pack's name.

        Returns:
            Optional[RulePack]: The pack, or ``None`` when there is none of that name.
        """
        return next((pack for pack in self.packs or [] if pack.name == name), None)

    def off_rules(self, language: str) -> List[str]:
        """List the rules turned off in the language pack of a name.

        Args:
            language (str): The language, which is the pack's name.

        Returns:
            List[str]: The rules turned off, or an empty list when there is no such language pack.
        """
        pack = self.pack(language)
        if pack is None or not pack.is_language:
            return []
        return [item.rule for item in pack.off]
