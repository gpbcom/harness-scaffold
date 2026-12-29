from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult


class MeasuredRow:
    """The rule of the rows the head-to-head measures (REQ-T11-10)."""

    ############################
    # Publicly Exposed Methods #
    ############################

    def differ(self, benchmark: Benchmark, result: HeadToHeadResult) -> List[str]:
        """List the measured rows and cells that differ from the result of the head-to-head.

        Args:
            benchmark (Benchmark): The benchmark.
            result (HeadToHeadResult): The result of the head-to-head.

        Returns:
            List[str]: ``<criterion> unknown`` and ``<contender>/<criterion>``, sorted.
        """
        rows = {item.id: item.head_to_head for item in benchmark.criteria if item.head_to_head is not None}
        contenders = result.contenders()
        unknown = [
            f"{criterion} unknown"
            for criterion, row in rows.items()
            if all(result.cell(row, contender) is None for contender in contenders)
        ]
        cells = [
            f"{cell.contender}/{cell.criterion}"
            for cell in benchmark.cells
            if cell.criterion in rows
            and cell.contender in contenders
            and (cell.value is None or cell.value != result.cell(rows[cell.criterion], cell.contender))
        ]
        return sorted(unknown + cells)
