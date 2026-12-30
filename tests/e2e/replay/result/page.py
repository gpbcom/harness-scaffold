from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Sequence, Tuple

# First-party imports
from tests.e2e.benchmark.page.page import ResultPage
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.comparison.delta import MeasureDelta


class ReplayPage:
    """Writes the result of one run of the replay suite as a Markdown page (REQ-T11-07, criteria 2, 3 and 8).

    Attributes:
        TITLE (str): The first line of the page.
        MODES (Tuple[str, ...]): The modes a run has.
        STAND_IN_LINE (str): What a run with stand-in agents says of its measures.
        FLAG_LINE (str): The verdict of a flagged change.
        CLEAR_LINE (str): The verdict of a change that is not flagged.
        SECTIONS (Tuple[str, ...]): The headings of the page, in order.

    Notes:
        - The format is the plan's proposal (TKT-8): the title, then the change with its kind and mode, the comparison
          as a table of one row per ticket and measure, the verdict and the cost.
        - A spread is written ``median [low, high]``, each to four decimals, as the cost is.
    """

    TITLE: ClassVar[str] = "# The replay suite: the result"
    MODES: ClassVar[Tuple[str, ...]] = ("stand-in", "full")
    STAND_IN_LINE: ClassVar[str] = "Stand-in agents: no measure holds until the paid run."
    FLAG_LINE: ClassVar[str] = (
        "Flagged: worse than the baseline beyond the spread. "
        "It ships only with the maintainer's decision in the release notes."
    )
    CLEAR_LINE: ClassVar[str] = "Not flagged: within the spread of the baseline."
    SECTIONS: ClassVar[Tuple[str, ...]] = ("## Change", "## Comparison", "## Verdict", "## Cost")

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, cells: Sequence[str]) -> str:
        """Write one row of a table.

        Args:
            cells (Sequence[str]): The text of each cell.

        Returns:
            str: The row, each cell kept on one line and its pipes escaped.
        """
        return "| " + " | ".join(" ".join(cell.split()).replace("|", "\\|") for cell in cells) + " |"

    def _spread(self, spread: MeasureSpread) -> str:
        """Write one spread.

        Args:
            spread (MeasureSpread): The spread.

        Returns:
            str: The median, then the lowest and highest values in brackets.
        """
        return f"{spread.median:.4f} [{spread.low:.4f}, {spread.high:.4f}]"

    def _change(self, change: str, kind: str, mode: str) -> List[str]:
        """Write what was changed and how it ran.

        Args:
            change (str): The change.
            kind (str): The kind of the change.
            mode (str): The mode of the run.

        Returns:
            List[str]: The lines of the section.
        """
        lines = [f"- Change: {change}", f"- Kind: {kind}", f"- Mode: {mode}"]
        if mode == "stand-in":
            lines += ["", self.STAND_IN_LINE]
        return lines

    def _comparison(self, deltas: Sequence[MeasureDelta]) -> List[str]:
        """Write the table of the deltas.

        Args:
            deltas (Sequence[MeasureDelta]): The deltas of the comparison.

        Returns:
            List[str]: The lines of the section.
        """
        header = ["Ticket", "Measure", "Current", "Changed", "Worse"]
        rows = [
            [
                delta.ticket,
                delta.measure,
                self._spread(delta.current),
                self._spread(delta.changed),
                "yes" if delta.worse else "no",
            ]
            for delta in deltas
        ]
        return [self._row(header), self._row(["---"] * len(header)), *(self._row(row) for row in rows)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(
        self, change: str, kind: str, deltas: Sequence[MeasureDelta], flagged: bool, mode: str, cost_usd: float
    ) -> str:
        """Render the result, with no date, so that the same input gives the same text.

        Args:
            change (str): The change.
            kind (str): The kind of the change.
            deltas (Sequence[MeasureDelta]): The deltas of the comparison.
            flagged (bool): Whether the change is flagged.
            mode (str): The mode of the run.
            cost_usd (float): The cost of the run, in US dollars.

        Returns:
            str: The Markdown page.

        Raises:
            ValueError: If the mode is not one of ``MODES``.
        """
        if mode not in self.MODES:
            raise ValueError(f"Invalid mode: {mode!r}. Must be one of {', '.join(self.MODES)}.")
        bodies = [
            self._change(change, kind, mode),
            self._comparison(deltas),
            [self.FLAG_LINE if flagged else self.CLEAR_LINE],
            [f"{cost_usd:.4f} USD"],
        ]
        lines = [self.TITLE]
        for heading, body in zip(self.SECTIONS, bodies, strict=True):
            lines += ["", heading, "", *body]
        return "\n".join(lines) + "\n"

    def write(self, text: str, target: Path) -> Path:
        """Write the page as the head-to-head writes its own, creating the folders above it.

        Args:
            text (str): The page.
            target (Path): The file to write.

        Returns:
            Path: The file written.
        """
        return ResultPage().write(text, target)
