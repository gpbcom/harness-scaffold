from __future__ import annotations

# Standard library imports
from typing import List, NamedTuple, Optional


class Scene(NamedTuple):
    """One scene of the storyboard (REQ-T11-09).

    Attributes:
        id (str): The id of the scene.
        kind (str): ``card`` or ``terminal``.
        duration_s (float): How long the scene lasts.
        caption (List[str]): The lines of the caption.
        chapter (str): The page name of ``docs/manual/`` that covers the scene.
        command (Optional[str]): The command typed, ``None`` without one.
        card (Optional[str]): The file name of ``packaging/demo/card/`` shown, ``None`` without one.
        topic (Optional[str]): The topic of the scene, ``None`` without one.
        not_live (Optional[str]): What the scene states is not shown live, ``None`` without it.
    """

    id: str
    kind: str
    duration_s: float
    caption: List[str]
    chapter: str
    command: Optional[str]
    card: Optional[str]
    topic: Optional[str]
    not_live: Optional[str]
