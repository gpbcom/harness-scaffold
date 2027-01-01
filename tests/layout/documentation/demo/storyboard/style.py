from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class Style(NamedTuple):
    """The look of the screencast, as the storyboard states it (REQ-T11-09).

    Attributes:
        font (str): The name of the font.
        font_version (str): The version of the font.
        font_licence (str): The licence of the font.
        font_size_px (int): The size of the text.
        columns (int): The width of the terminal in characters.
        width_px (int): The width of a frame.
        height_px (int): The height of a frame.
        frame_rate (int): The number of frames a second.
        background (str): The colour of the background.
        foreground (str): The colour of the text.
        accent (str): The colour of the highlights.
        caption_foreground (str): The colour of the caption text.
        caption_background (str): The colour behind the caption.
        prompt (str): The prompt shown before a command.
    """

    font: str
    font_version: str
    font_licence: str
    font_size_px: int
    columns: int
    width_px: int
    height_px: int
    frame_rate: int
    background: str
    foreground: str
    accent: str
    caption_foreground: str
    caption_background: str
    prompt: str
