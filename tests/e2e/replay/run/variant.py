from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, NamedTuple


class EngineVariant(NamedTuple):
    """One variant of the engine the reference tickets are replayed under (REQ-T11-07).

    Attributes:
        name (str): ``current``, ``changed`` or a trial's name, in kebab-case.
        engine (Path): The ``hscaffold`` script the variant runs.
        overrides (Dict[str, str]): Extra placeholder values for the frozen steps.
    """

    name: str
    engine: Path
    overrides: Dict[str, str]
