from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class ProgressFormat:
    """How the progress reports write a model, a duration, a moment, a token count and a table cell.

    Attributes:
        MODEL_ICONS (Tuple[Tuple[str, str], ...]): For each model family, the text it is shown with.
        RESULT_WIDTH (int): The characters of a result shown before it is cut.
        logger (Logger): Logger instance.

    Notes:
        The class is silent, because it formats every row of every report.
    """

    MODEL_ICONS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("opus", "🟣 opus"),
        ("sonnet", "🔵 sonnet"),
        ("haiku", "🟢 haiku"),
        ("fable", "🟠 fable"),
    )
    RESULT_WIDTH: ClassVar[int] = 80

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the formatter.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def model_icon(self, model: str) -> str:
        """Return a model with its icon.

        Args:
            model (str): The model name.

        Returns:
            str: ``🟣 opus``, ``🔵 sonnet``, ``🟢 haiku`` or ``🟠 fable`` for their families, else ``⚪`` and the name.
        """
        return next((icon for key, icon in self.MODEL_ICONS if key in model), f"⚪ {model or 'model?'}")

    def short(self, seconds: Optional[float]) -> str:
        """Return a duration as minutes and seconds.

        Args:
            seconds (Optional[float]): The duration.

        Returns:
            str: ``4m05s``, or ``?`` when unknown.
        """
        self.logger.debug("Returning a duration as minutes and seconds.")
        if seconds is None:
            return "?"
        minutes, secs = divmod(int(seconds), 60)
        return f"{minutes}m{secs:02d}s"

    def span(self, seconds: Optional[float]) -> str:
        """Return a duration with its hours when it has some.

        Args:
            seconds (Optional[float]): The duration.

        Returns:
            str: ``1h04m05s`` or ``4m05s``, or ``?`` when unknown.
        """
        self.logger.debug("Returning a duration with its hours when it has some.")
        if seconds is None:
            return "?"
        hours, rest = divmod(int(seconds), 3600)
        minutes, secs = divmod(rest, 60)
        return f"{hours}h{minutes:02d}m{secs:02d}s" if hours else f"{minutes}m{secs:02d}s"

    def clock(self, moment: Optional[float]) -> str:
        """Return a moment as a local date and time.

        Args:
            moment (Optional[float]): The moment, in seconds since the epoch.

        Returns:
            str: ``2026-11-28 10:00:00``, or ``?`` when unknown.
        """
        return datetime.fromtimestamp(moment).strftime("%Y-%m-%d %H:%M:%S") if moment else "?"

    def figure(self, value: int) -> str:
        """Return a token count rounded as the reports show it.

        Args:
            value (int): The tokens.

        Returns:
            str: ``1.50M`` from a million, else thousands as ``155k``.
        """
        return f"{value / 1_000_000:.2f}M" if value >= 1_000_000 else f"{value // 1000}k"

    def cell(self, text: str) -> str:
        """Return a value as one cell of a Markdown table: on one line, its pipes escaped.

        Args:
            text (str): The value.

        Returns:
            str: The cell text.
        """
        return " ".join(text.split()).replace("|", "\\|")

    def summarise(self, result: JsonTypes.Value) -> str:
        """Return an agent's result in one short line.

        Args:
            result (JsonTypes.Value): What the agent returned.

        Returns:
            str: Its first five scalar fields and list sizes, or its text cut to 80 characters.
        """
        self.logger.debug("Returning an agent's result in one short line.")
        if not isinstance(result, dict):
            text = str(result)
            return (text[: self.RESULT_WIDTH] + "…") if result and len(text) > self.RESULT_WIDTH else str(result or "")
        parts: List[str] = []
        for key, value in result.items():
            if isinstance(value, list):
                parts.append(f"{key}: {len(value)}")
            elif isinstance(value, (int, float, bool)) or (isinstance(value, str) and len(value) <= 40):
                parts.append(f"{key}: {value}")
            if len(parts) == 5:
                break
        return ", ".join(parts)
