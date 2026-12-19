from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Union

# Third-party imports
import yaml
from jsonschema import validators
from pydantic import JsonValue


class HostSchema:
    """The published schema of one Git host's pipeline file, read from ``schema/`` with no network."""

    def __init__(self, host: str) -> None:
        folder = Path(__file__).resolve().parent / "schema"
        self.host = host
        self.schema = json.loads((folder / f"{host}.json").read_text(encoding="utf-8"))

    def problems(self, text: str) -> List[str]:
        """Give the sorted messages of the schema for a pipeline text, empty when it passes."""
        loaded = yaml.safe_load(text)
        if isinstance(loaded, dict):
            loaded = self._restore_on(loaded)
        validator = validators.validator_for(self.schema)(self.schema)
        return sorted(
            f"{'/'.join(str(part) for part in error.absolute_path)}: {error.message}"
            for error in validator.iter_errors(loaded)
        )

    def _restore_on(self, data: Dict[Union[str, bool], JsonValue]) -> Dict[Union[str, bool], JsonValue]:
        """Turn PyYAML's top-level key ``True`` back into ``on``."""
        return {("on" if key is True else key): value for key, value in data.items()}
