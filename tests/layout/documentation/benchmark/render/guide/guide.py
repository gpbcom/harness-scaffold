from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Tuple

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.contender import Contender


class ToolGuide:
    """The guide by context and the combinations of tools, rendered in Markdown (REQ-T11-10).

    Attributes:
        CONTEXT_HEADER (ClassVar[Tuple[str, ...]]): The heading of each column of the guide by context.
        COMBINATION_HEADER (ClassVar[Tuple[str, ...]]): The heading of each column of the combinations.
        NO_CONTEXT (ClassVar[str]): What is said when no context is listed.
        NO_COMBINATION (ClassVar[str]): What is said when no combination is listed.
    """

    CONTEXT_HEADER: ClassVar[Tuple[str, ...]] = ("Context", "Use", "Why", "Where Harness-Scaffold stands")
    COMBINATION_HEADER: ClassVar[Tuple[str, ...]] = ("Combination", "Tools", "How", "Why")
    NO_CONTEXT: ClassVar[str] = "No context is listed."
    NO_COMBINATION: ClassVar[str] = "No combination is listed."

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, cells: List[str]) -> str:
        """Write one row of a table.

        Args:
            cells (List[str]): The text of each cell.

        Returns:
            str: The row, each cell on one line with its pipes escaped.
        """
        return "| " + " | ".join(self.flat(cell).replace("|", "\\|") for cell in cells) + " |"

    def _links(self, benchmark: Benchmark, contenders: List[str]) -> str:
        """Write the links of several contenders.

        Args:
            benchmark (Benchmark): The benchmark.
            contenders (List[str]): The ids of the contenders.

        Returns:
            str: Their links, separated by commas.

        Raises:
            ValueError: If a contender is unknown.
        """
        return ", ".join(self.link(benchmark, contender) for contender in contenders)

    ############################
    # Publicly Exposed Methods #
    ############################

    def flat(self, text: str) -> str:
        """Write a text on one line.

        Args:
            text (str): The text.

        Returns:
            str: The text, each line break written as a space and none left at the end.
        """
        return " ".join(text.splitlines())

    def table(self, header: Tuple[str, ...], rows: List[List[str]]) -> str:
        """Write a table.

        Args:
            header (Tuple[str, ...]): The heading of each column.
            rows (List[List[str]]): The cells of each row.

        Returns:
            str: The header, the separator and the rows.
        """
        lines = [list(header), ["---"] * len(header), *rows]
        return "\n".join(self._row(cells) for cells in lines)

    def contender(self, benchmark: Benchmark, contender: str) -> Contender:
        """Give one contender of the benchmark.

        Args:
            benchmark (Benchmark): The benchmark.
            contender (str): The id of the contender.

        Returns:
            Contender: The contender.

        Raises:
            ValueError: If the contender is unknown.
        """
        found = next((listed for listed in benchmark.contenders if listed.id == contender), None)
        if found is None:
            raise ValueError(
                f"Invalid contender: {contender!r}. "  # noqa: E501
                "Must be the id of a contender of the benchmark."
            )
        return found

    def link(self, benchmark: Benchmark, contender: str) -> str:
        """Write the name of a contender, linked to its first source.

        Args:
            benchmark (Benchmark): The benchmark.
            contender (str): The id of the contender.

        Returns:
            str: The Markdown link, or the bare name when the contender has no source.

        Raises:
            ValueError: If the contender is unknown.
        """
        found = self.contender(benchmark, contender)
        name = self.flat(found.name)
        return f"[{name}]({found.sources[0].url})" if found.sources else name

    def contexts(self, benchmark: Benchmark) -> str:
        """Write the guide by context.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: One row per context in file order, or a sentence when there is none.

        Raises:
            ValueError: If a context uses an unknown contender.
        """
        if not benchmark.contexts:
            return self.NO_CONTEXT
        rows = [
            [context.context, self._links(benchmark, context.use), context.why, context.engine]
            for context in benchmark.contexts
        ]
        return self.table(self.CONTEXT_HEADER, rows)

    def combinations(self, benchmark: Benchmark) -> str:
        """Write the combinations of tools.

        Args:
            benchmark (Benchmark): The benchmark.

        Returns:
            str: One row per combination in file order, or a sentence when there is none.

        Raises:
            ValueError: If a combination names an unknown contender.
        """
        if not benchmark.combinations:
            return self.NO_COMBINATION
        rows = [
            [combination.title, self._links(benchmark, combination.tools), combination.how, combination.why]
            for combination in benchmark.combinations
        ]
        return self.table(self.COMBINATION_HEADER, rows)
