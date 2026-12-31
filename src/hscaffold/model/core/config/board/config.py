from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, SerializerFunctionWrapHandler, field_validator, model_serializer

# First-party imports
from hscaffold.model.core.config.board.exception import SEBoardConfigInvalidCloseDone, SEBoardConfigInvalidWatch
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.core.config.harness_section import HarnessSection


class BoardConfig(HarnessSection):
    """The ``board`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``board``.
        close_done (bool): Whether the items of what is done are closed, ``true`` by default.
        watch (Optional[BoardWatchConfig]): The ``board.watch`` section, absent unless written.
    """

    SECTION: ClassVar[str] = "board"

    close_done: bool = Field(default=True, description="Whether the items of what is done are closed.")
    watch: Optional[BoardWatchConfig] = Field(default=None, description="The watch settings, absent unless written.")

    @field_validator("close_done", mode="before")
    def validate_close_done(cls, value: JsonValue) -> JsonValue:
        """Check that ``close-done`` is true or false.

        Args:
            value (JsonValue): The raw setting, or ``None``.

        Returns:
            JsonValue: ``True`` for ``None``, else the boolean.

        Raises:
            SEBoardConfigInvalidCloseDone: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return True
        if isinstance(value, bool):
            return value
        raise SEBoardConfigInvalidCloseDone(f"Invalid board.close-done: {value!r}.", "Must be true or false.")

    @field_validator("watch", mode="before")
    def validate_watch(cls, value: Union[JsonValue, BoardWatchConfig]) -> Union[JsonValue, BoardWatchConfig]:
        """Check that the watch section is a mapping, whose keys its own model then checks.

        Args:
            value (Union[JsonValue, BoardWatchConfig]): The raw section, or its model.

        Returns:
            Union[JsonValue, BoardWatchConfig]: The value, unchanged.

        Raises:
            SEBoardConfigInvalidWatch: If it is neither a mapping nor a watch model.
        """
        if value is None or isinstance(value, (dict, BoardWatchConfig)):
            return value
        raise SEBoardConfigInvalidWatch(
            f"Invalid board.watch: {value!r}.", "Must be a mapping, such as {max-files: 2}."
        )

    @model_serializer(mode="wrap")
    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the section, leaving out ``watch`` while it is ``None``.

        Args:
            handler (Callable): The default serialiser.

        Returns:
            Dict[str, JsonValue]: The dump, without an unset ``watch`` key.
        """
        data = handler(self)
        return {key: item for key, item in data.items() if item is not None or key != "watch"}

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def effective_watch(self) -> BoardWatchConfig:
        """Return the watch settings that apply.

        Returns:
            BoardWatchConfig: ``watch``, or the defaults while it is ``None``.
        """
        if self.watch is None:
            return BoardWatchConfig()
        return self.watch
