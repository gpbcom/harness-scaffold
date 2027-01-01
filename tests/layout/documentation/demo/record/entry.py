from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple, Optional


class RecordEntry(NamedTuple):
    """One scene of the text record of the screencast.

    Attributes:
        scene_id (str): The id of the scene.
        kind (str): ``card`` or ``terminal``.
        caption (List[str]): The caption lines.
        command (Optional[str]): The command of a terminal scene.
        card (Optional[str]): The card file of a card scene.
        output (str): The masked output of a terminal scene, empty for a card scene.
    """

    scene_id: str
    kind: str
    caption: List[str]
    command: Optional[str]
    card: Optional[str]
    output: str
