from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Set

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.harness.pack.exception import SEPacksConfigInvalidIndex
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig
from hscaffold.model.core.config.harness_section import HarnessSection


class PacksConfig(HarnessSection):
    """The ``packs`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``packs``.
        index (List[PackIndexConfig]): The pack indexes, in the order they are resolved, each URL once.
    """

    SECTION: ClassVar[str] = "packs"

    index: List[PackIndexConfig] = Field(
        default_factory=list, description="The pack indexes, in the order they are resolved, each URL once."
    )

    @field_validator("index", mode="before")
    def validate_index(cls, value: JsonValue) -> JsonValue:
        """Check that the pack indexes are a list.

        Args:
            value (JsonValue): The raw indexes, or ``None``.

        Returns:
            JsonValue: An empty list for ``None``, else the list, its items left to ``PackIndexConfig``.

        Raises:
            SEPacksConfigInvalidIndex: If the value is neither ``None`` nor a list.
        """
        if value is None:
            return []
        if isinstance(value, list):
            return value
        raise SEPacksConfigInvalidIndex(
            f"Invalid packs.index: a {type(value).__name__} where a list is expected.",
            "Give a list of {url, tag} mappings.",
        )

    @model_validator(mode="after")
    def validate_index_urls(self) -> PacksConfig:  # noqa: N804
        """Check that no URL is listed twice.

        Returns:
            PacksConfig: The model.

        Raises:
            SEPacksConfigInvalidIndex: If a URL is listed twice.
        """
        seen: Set[str] = set()
        for index in self.index:
            if index.url in seen:
                raise SEPacksConfigInvalidIndex(
                    f"Invalid packs.index: the url {index.url!r} is listed twice.",
                    "Give each index url once.",
                )
            seen.add(index.url)
        return self
