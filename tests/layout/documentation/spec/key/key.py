from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Set, Type, get_args

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.personal.settings import PersonalSettings


class ConfigKeys:
    """The dotted keys of ``harness.yaml`` and of the personal settings, read from their models.

    Notes:
        - Only a dotted name whose first word is a key of one of the two files is judged, so a file name or a Python
          name never is.
        - A ``<placeholder>``, a ``*`` and a ``[]`` stand for any key of an open map or a list.
        - A key that names a credential is never a key of these files, by the engine's own rule, so a page that shows
          one shows what is refused.
    """

    DOTTED: ClassVar[re.Pattern[str]] = re.compile(
        r"([a-z][a-z0-9-]*(?:\[\])?(?:\.(?:[a-z][a-z0-9-]*|<[^>.]+>|\*)(?:\[\])?)+)(?::.*)?"
    )
    FILE_SUFFIXES: ClassVar[Set[str]] = {"json", "md", "py", "toml", "yaml", "yml"}

    def __init__(self) -> None:
        self.keys: Set[str] = set()
        self.open: Set[str] = set()
        for model in (HarnessConfig, PersonalSettings):
            self._collect(model, "")
        self.roots: Set[str] = {key.split(".")[0] for key in self.keys}

    def _models(self, annotation: Optional[type]) -> List[Type[BaseModel]]:
        if isinstance(annotation, type) and issubclass(annotation, BaseModel):
            return [annotation]
        return [model for argument in get_args(annotation) for model in self._models(argument)]

    def _collect(self, model: Type[BaseModel], prefix: str) -> None:
        for name, field in model.model_fields.items():
            key = f"{prefix}{field.alias or name.replace('_', '-')}"
            self.keys.add(key)
            nested = self._models(field.rebuild_annotation())
            if not nested:
                self.open.add(key)
            for child in nested:
                self._collect(child, f"{key}.")

    def _known(self, key: str) -> bool:
        parts = key.split(".")
        if any(part in ("*",) or part.startswith("<") for part in parts):
            parts = parts[: next(i for i, p in enumerate(parts) if p == "*" or p.startswith("<"))]
            return ".".join(parts) in self.keys
        return key in self.keys or any(".".join(parts[:length]) in self.open for length in range(1, len(parts)))

    def unknown(self, span: str) -> Optional[str]:
        """Return the key a span names when no model of a configuration file has it, else ``None``."""
        dotted = self.DOTTED.fullmatch(span)
        if dotted is None:
            return None
        key = dotted.group(1)
        parts = key.replace("[]", "").split(".")
        if parts[0] not in self.roots or parts[-1] in self.FILE_SUFFIXES or HarnessSection.is_credential(parts[-1]):
            return None
        return None if self._known(".".join(parts)) else key
