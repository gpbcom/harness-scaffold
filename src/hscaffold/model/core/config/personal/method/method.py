from __future__ import annotations

# Standard library imports
from pathlib import PurePosixPath, PureWindowsPath
from re import fullmatch
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.personal.method.exception import (
    SEPersonalMethodInvalidOverridesDir,
    SEPersonalMethodInvalidRules,
    SEPersonalMethodInvalidWorkflow,
)


class PersonalMethod(HarnessSection):
    """The ``method`` section of the personal settings: how the person works on their own tickets.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``method``.
        NAME_PATTERN (ClassVar[str]): The pattern the name of a pack matches.
        RULE_SUFFIX (ClassVar[str]): The suffix of a rule file.
        HOME_MARK (ClassVar[str]): The first character of a path under the home folder.
        workflow (Optional[str]): The name of an installed pack or of a personal pack, or ``None``.
        overrides_dir (Optional[str]): A folder outside the repository, absolute or under the home folder, or
            ``None``. Its key is ``overrides-dir``.
        rules (List[str]): The rule files, each absolute or under the home folder, each once.
    """

    SECTION: ClassVar[str] = "method"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9][a-z0-9-]*$"
    RULE_SUFFIX: ClassVar[str] = ".yaml"
    HOME_MARK: ClassVar[str] = "~"

    workflow: Optional[str] = Field(default=None, description="The name of an installed pack or of a personal pack.")
    overrides_dir: Optional[str] = Field(default=None, description="The folder of the personal overrides.")
    rules: List[str] = Field(default=[], description="The personal rule files.")

    @field_validator("workflow", mode="before")
    def validate_workflow(cls, value: JsonValue) -> JsonValue:
        """Check that the workflow is ``None`` or the name of a pack.

        Args:
            value (JsonValue): The raw workflow.

        Returns:
            JsonValue: ``None``, or the stripped name.

        Raises:
            SEPersonalMethodInvalidWorkflow: If the value is neither ``None`` nor a string that matches the pattern.
        """
        if value is None:
            return None
        if isinstance(value, str) and fullmatch(cls.NAME_PATTERN, value.strip()):
            return value.strip()
        raise SEPersonalMethodInvalidWorkflow(
            "Invalid method.workflow: not the name of a pack.",
            "Give a name of lower-case letters, digits and hyphens that starts with a letter or a digit.",
        )

    @field_validator("overrides_dir", mode="before")
    def validate_overrides_dir(cls, value: JsonValue) -> JsonValue:
        """Check that the folder is ``None``, absolute or under the home folder.

        Args:
            value (JsonValue): The raw folder.

        Returns:
            JsonValue: ``None``, or the stripped path.

        Raises:
            SEPersonalMethodInvalidOverridesDir: If the value is neither ``None`` nor such a path.
        """
        if value is None:
            return None
        if isinstance(value, str):
            path = value.strip()
            if (
                path.startswith(cls.HOME_MARK)
                or PurePosixPath(path).is_absolute()
                or PureWindowsPath(path).is_absolute()
            ):
                return path
        raise SEPersonalMethodInvalidOverridesDir(
            f"Invalid method.overrides-dir: {value!r}.",
            f"Must be an absolute path or start with {cls.HOME_MARK!r}.",
        )

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> List[str]:
        """Check that the rules are a list of distinct rule files, absolute or under the home folder.

        Args:
            value (JsonValue): The raw rules.

        Returns:
            List[str]: The stripped paths, or an empty list for ``None``.

        Raises:
            SEPersonalMethodInvalidRules: If the value is not a list, a path is refused or a path is repeated.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEPersonalMethodInvalidRules(
                f"Invalid method.rules: a {type(value).__name__} where a list is expected.",
                "Must be a list of paths of rule files.",
            )
        paths: List[str] = []
        for item in value:
            path = item.strip() if isinstance(item, str) else ""
            located = (
                path.startswith(cls.HOME_MARK)
                or PurePosixPath(path).is_absolute()
                or PureWindowsPath(path).is_absolute()
            )
            if not located or not path.endswith(cls.RULE_SUFFIX) or path in paths:
                raise SEPersonalMethodInvalidRules(
                    f"Invalid method.rules: {item!r}.",
                    f"Must be an absolute path or start with {cls.HOME_MARK!r}, end {cls.RULE_SUFFIX!r} "
                    "and be listed once.",
                )
            paths.append(path)
        return paths

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def empty(self) -> bool:
        """Tell whether the person set nothing of the method.

        Returns:
            bool: ``True`` when no workflow, folder or rule is set.
        """
        return self.workflow is None and self.overrides_dir is None and not self.rules
