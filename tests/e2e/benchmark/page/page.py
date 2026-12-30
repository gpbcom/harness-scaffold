from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.session.verdict import CriterionVerdict
from tests.e2e.benchmark.spread.spread import MeasureSpread


class ResultPage:
    """Writes the result of the head-to-head as a Markdown page (REQ-T11-06, criteria 3 to 7).

    Attributes:
        TITLE (str): The first line of the page.
        MODES (Tuple[str, ...]): The modes a run has.
        STAND_IN_LINE (str): What a run with stand-in agents says of its scores.
        SECTIONS (Tuple[str, ...]): The headings of the page, in order.
        PLAIN_SESSION_SECTION (str): The heading that follows the gaps when there are verdicts against a plain
            session.
    """

    TITLE: ClassVar[str] = "# The head-to-head against BMAD and OpenSpec: the result"
    MODES: ClassVar[Tuple[str, ...]] = ("stand-in", "full")
    STAND_IN_LINE: ClassVar[str] = "Stand-in agents: no contender's score holds until the full run."
    SECTIONS: ClassVar[Tuple[str, ...]] = (
        "## Run",
        "## Versions",
        "## Matrix",
        "## Gaps",
        "## Spread",
        "## Stability",
        "## Tokens and cost",
        "## Tracked, not scored",
    )
    PLAIN_SESSION_SECTION: ClassVar[str] = "## Against a plain session"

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

    def _table(self, header: Sequence[str], rows: Sequence[Sequence[str]]) -> List[str]:
        """Write a table.

        Args:
            header (Sequence[str]): The title of each column.
            rows (Sequence[Sequence[str]]): The cells of each row.

        Returns:
            List[str]: The lines of the table.
        """
        return [self._row(header), self._row(["---"] * len(header)), *(self._row(row) for row in rows)]

    def _run(self, mode: str) -> List[str]:
        """Write how the head-to-head ran.

        Args:
            mode (str): The mode of the run.

        Returns:
            List[str]: The lines of the section.
        """
        lines = [f"Mode: {mode}."]
        if mode == "stand-in":
            lines += ["", self.STAND_IN_LINE]
        return lines

    def _versions(self, matrix: ScoreMatrix) -> List[str]:
        """Write the version of each contender.

        Args:
            matrix (ScoreMatrix): The re-scored matrix.

        Returns:
            List[str]: The lines of the section.
        """
        return self._table(["Contender", "Version"], [[name, version] for name, version in matrix.versions.items()])

    def _matrix(self, matrix: ScoreMatrix) -> List[str]:
        """Write the re-scored criteria.

        Args:
            matrix (ScoreMatrix): The re-scored matrix.

        Returns:
            List[str]: The lines of the section.
        """
        contenders = list(dict.fromkeys([*matrix.versions, *(name for row in matrix.rows for name in row.values)]))
        rows: List[List[str]] = []
        for scored in matrix.rows:
            values = [scored.values.get(name) for name in contenders]
            cells = ["not measured" if value is None else f"{value:.2f}" for value in values]
            rows.append([scored.criterion.id, scored.criterion.title, *cells, scored.winner or "none"])
        return self._table(["Criterion", "Title", *contenders, "Winner"], rows)

    def _gaps(self, matrix: ScoreMatrix) -> List[str]:
        """Write the criteria the subject does not win.

        Args:
            matrix (ScoreMatrix): The re-scored matrix.

        Returns:
            List[str]: The lines of the section.
        """
        if not matrix.gaps:
            return ["None."]
        rows = [[gap.criterion_id, gap.reason, gap.next_step] for gap in matrix.gaps]
        return self._table(["Criterion", "Reason", "Next step"], rows)

    def _plain_session(self, verdicts: Sequence[CriterionVerdict]) -> List[str]:
        """Write, for each criterion, whether the subject beats the plain session.

        Args:
            verdicts (Sequence[CriterionVerdict]): The verdicts.

        Returns:
            List[str]: The lines of the section.
        """
        rows: List[List[str]] = []
        for verdict in verdicts:
            values = (verdict.subject, verdict.baseline)
            cells = ["not measured" if value is None else f"{value:.2f}" for value in values]
            beaten = "not measured" if verdict.beaten is None else "yes" if verdict.beaten else "no"
            rows.append([verdict.criterion_id, *cells, beaten])
        return self._table(["Criterion", "Harness-Scaffold", "Plain session", "Harness-Scaffold beats it"], rows)

    def _spread(self, spreads: Sequence[MeasureSpread]) -> List[str]:
        """Write how the model measures spread across the runs.

        Args:
            spreads (Sequence[MeasureSpread]): The spreads.

        Returns:
            List[str]: The lines of the section.
        """
        rows = [[str(value) for value in spread] for spread in spreads]
        return self._table(["Contender", "Sample", "Measure", "Median", "Low", "High", "Runs"], rows)

    def _stability(self, unstable: Sequence[str]) -> List[str]:
        """Write what differs between runs though no model decides it.

        Args:
            unstable (Sequence[str]): The names of what differs.

        Returns:
            List[str]: The lines of the section.
        """
        return [f"- {name}" for name in unstable] if unstable else ["Stable."]

    def _usage(self, matrix: ScoreMatrix) -> List[str]:
        """Write the tokens and the cost of each contender.

        Args:
            matrix (ScoreMatrix): The re-scored matrix.

        Returns:
            List[str]: The lines of the section.
        """
        rows = [[name, str(tokens), f"{cost:.4f}"] for name, (tokens, cost) in matrix.usage.items()]
        return self._table(["Contender", "Tokens", "Cost (USD)"], rows)

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(
        self,
        matrix: ScoreMatrix,
        spreads: Sequence[MeasureSpread],
        unstable: Sequence[str],
        mode: str,
        verdicts: Optional[Sequence[CriterionVerdict]] = None,
    ) -> str:
        """Render the result, with no date, so that the same input gives the same text.

        Args:
            matrix (ScoreMatrix): The re-scored matrix.
            spreads (Sequence[MeasureSpread]): The spreads of the model measures.
            unstable (Sequence[str]): What differs between runs though no model decides it.
            mode (str): The mode of the run.
            verdicts (Optional[Sequence[CriterionVerdict]]): The verdicts against a plain session, whose section follows
                the gaps, or ``None`` for a page without it.

        Returns:
            str: The Markdown page.

        Raises:
            ValueError: If the mode is not one of ``MODES``.
        """
        if mode not in self.MODES:
            raise ValueError(f"Invalid mode: {mode!r}. Must be one of {', '.join(self.MODES)}.")
        bodies = [
            self._run(mode),
            self._versions(matrix),
            self._matrix(matrix),
            self._gaps(matrix),
            self._spread(spreads),
            self._stability(unstable),
            self._usage(matrix),
            [f"- {item}: tracked beside the result, not scored" for item in matrix.tracked],
        ]
        headings = list(self.SECTIONS)
        if verdicts is not None:
            position = headings.index("## Gaps") + 1
            headings.insert(position, self.PLAIN_SESSION_SECTION)
            bodies.insert(position, self._plain_session(verdicts))
        lines = [self.TITLE]
        for heading, body in zip(headings, bodies, strict=True):
            lines += ["", heading, "", *body]
        return "\n".join(lines) + "\n"

    def write(self, text: str, target: Path) -> Path:
        """Write the page, creating the folders above it.

        Args:
            text (str): The page.
            target (Path): The file to write.

        Returns:
            Path: The file written.
        """
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
        return target
