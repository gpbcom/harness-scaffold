from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer,
)

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.exception import (
    SEPlanTaskInvalidAgent,
    SEPlanTaskInvalidBrief,
    SEPlanTaskInvalidChanges,
    SEPlanTaskInvalidCovers,
    SEPlanTaskInvalidDependsOn,
    SEPlanTaskInvalidDoneWhen,
    SEPlanTaskInvalidFiles,
    SEPlanTaskInvalidId,
    SEPlanTaskInvalidInterface,
    SEPlanTaskInvalidTitle,
)


class PlanTask(BaseModel):
    """One task of a plan's task graph (E-F5-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ID_PATTERN (ClassVar[str]): The shape of a task id and of each id of ``depends_on``.
        CHANGE_PATTERN (ClassVar[str]): The shape of a dotted public name of ``changes``.
        id (str): The task's id, as ``K01``.
        title (str): The task's title.
        agent (str): The agent kind that works the task.
        depends_on (List[str]): The ids of the tasks that must be done first.
        files (List[str]): The files the task may change.
        brief (str): What the task does.
        done_when (str): How the task is accepted.
        covers (List[str]): The requirements of the ticket the task meets.
        interface (str): The interface the tests and the code meet on, possibly empty.
        changes (List[str]): The public names the task renames, moves, removes or gives another signature, for
            their importers. Left out of every dump while empty.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    ID_PATTERN: ClassVar[str] = r"^K\d{2,}$"
    CHANGE_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"

    id: str = Field(description="The task's id, as K01.")
    title: str = Field(description="The task's title.")
    agent: str = Field(description="The agent kind that works the task.")
    depends_on: List[str] = Field(description="The ids of the tasks that must be done first.")
    files: List[str] = Field(description="The files the task may change.")
    brief: str = Field(description="What the task does.")
    done_when: str = Field(description="How the task is accepted.")
    covers: List[str] = Field(default=[], description="The requirements of the ticket the task meets.")
    interface: str = Field(default="", description="The interface the tests and the code meet on.")
    changes: List[str] = Field(
        default=[],
        description=(
            "The public names the task renames, moves, removes or gives another signature, for their importers."
        ),
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a string matching ``ID_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEPlanTaskInvalidId: If the value is no string or does not match.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ID_PATTERN, text):
            raise SEPlanTaskInvalidId(f"Invalid id: {value!r}.", "Must be K and at least two digits, as K01.")
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPlanTaskInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPlanTaskInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: JsonValue) -> str:
        """Check that ``agent`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPlanTaskInvalidAgent: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPlanTaskInvalidAgent(f"Invalid agent: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("depends_on", mode="before")
    def validate_depends_on(cls, value: JsonValue) -> List[str]:
        """Check that ``depends_on`` is a list of distinct strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEPlanTaskInvalidDependsOn: If the value is no list of distinct ids.
        """
        if not isinstance(value, list) or any(
            not isinstance(item, str) or not re.fullmatch(cls.ID_PATTERN, item.strip()) for item in value
        ):
            raise SEPlanTaskInvalidDependsOn(
                f"Invalid depends_on: {value!r}.", "Must be a list of distinct ids, as K01."
            )
        items = [str(item).strip() for item in value]
        if len(set(items)) != len(items):
            raise SEPlanTaskInvalidDependsOn(
                f"Invalid depends_on: {value!r}.", "Must be a list of distinct ids, as K01."
            )
        return items

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a list of distinct strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEPlanTaskInvalidFiles: If the value is no non-empty list of distinct non-empty strings.
        """
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEPlanTaskInvalidFiles(
                f"Invalid files: {value!r}.", "Must be a non-empty list of distinct non-empty strings."
            )
        items = [str(item).strip() for item in value]
        if len(set(items)) != len(items):
            raise SEPlanTaskInvalidFiles(
                f"Invalid files: {value!r}.", "Must be a non-empty list of distinct non-empty strings."
            )
        if not items:
            raise SEPlanTaskInvalidFiles(f"Invalid files: {value!r}.", "Must be a non-empty list.")
        return items

    @field_validator("brief", mode="before")
    def validate_brief(cls, value: JsonValue) -> str:
        """Check that ``brief`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPlanTaskInvalidBrief: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPlanTaskInvalidBrief(f"Invalid brief: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("done_when", mode="before")
    def validate_done_when(cls, value: JsonValue) -> str:
        """Check that ``done_when`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPlanTaskInvalidDoneWhen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPlanTaskInvalidDoneWhen(f"Invalid done_when: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("covers", mode="before")
    def validate_covers(cls, value: JsonValue) -> List[str]:
        """Check that ``covers`` is a list of distinct strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SEPlanTaskInvalidCovers: If the value is no list of distinct non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEPlanTaskInvalidCovers(
                f"Invalid covers: {value!r}.", "Must be a list of distinct non-empty strings."
            )
        items = [str(item).strip() for item in value]
        if len(set(items)) != len(items):
            raise SEPlanTaskInvalidCovers(
                f"Invalid covers: {value!r}.", "Must be a list of distinct non-empty strings."
            )
        return items

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text, possibly empty.

        Raises:
            SEPlanTaskInvalidInterface: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEPlanTaskInvalidInterface(f"Invalid interface: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> List[str]:
        """Check that ``changes`` is a list of dotted public names, and drop the repeated ones.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The names, stripped of spaces and backticks, each listed once in its first place.

        Raises:
            SEPlanTaskInvalidChanges: If the value is no list of names matching ``CHANGE_PATTERN``.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEPlanTaskInvalidChanges(f"Invalid changes: {value!r}.", "Must be a list of dotted public names.")
        names = [item.strip().strip("`") if isinstance(item, str) else "" for item in value]
        if any(not re.fullmatch(cls.CHANGE_PATTERN, name) for name in names):
            raise SEPlanTaskInvalidChanges(
                f"Invalid changes: {value!r}.", "Must be a list of dotted public names, as package.module.Name."
            )
        return list(dict.fromkeys(names))

    @model_serializer(mode="wrap")
    def serialize_task(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the task, leaving out the ``changes`` key while it holds no name.

        Args:
            handler (Callable): The default serialiser of the model.

        Returns:
            Dict[str, JsonValue]: The dumped task.

        Notes:
            - A task written before the field keeps its dump, so its plan keeps its digest and its approval.
        """
        data: Dict[str, JsonValue] = handler(self)
        if not self.changes:
            data.pop("changes", None)
        return data
