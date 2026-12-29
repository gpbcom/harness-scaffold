from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.guide.guide import ToolGuide


class ToolProfile:
    """The section of one tool, rendered in Markdown (REQ-T11-10).

    Attributes:
        guide (ToolGuide): Finds the contender and writes a text on one line.
    """

    def __init__(self, guide: Optional[ToolGuide] = None) -> None:
        """Create the renderer.

        Args:
            guide (Optional[ToolGuide]): The guide of the tools, a new one when ``None``.
        """
        self.guide = guide if guide else ToolGuide()

    ############################
    # Internal Helpers Methods #
    ############################

    def _citation(self, source: Source) -> str:
        """Write the citation of one source.

        Args:
            source (Source): The source.

        Returns:
            str: Its link, the day it was read and the mark of a vendor's page.
        """
        day = f"read {source.read.isoformat()}" if source.read else "read on an unknown date"
        mark = " (vendor)" if source.vendor else ""
        return f"[{source.url}]({source.url}), {day}{mark}"

    def _bullets(self, texts: List[str]) -> str:
        """Write one bullet line per text.

        Args:
            texts (List[str]): The texts.

        Returns:
            str: The bullet lines.
        """
        return "\n".join(f"- {self.guide.flat(text)}" for text in texts)

    ############################
    # Publicly Exposed Methods #
    ############################

    def citations(self, sources: List[Source]) -> str:
        """Write the citations of several sources.

        Args:
            sources (List[Source]): The sources.

        Returns:
            str: The citations, separated by semicolons, empty when there is no source.
        """
        return "; ".join(self._citation(source) for source in sources)

    def describe(self, benchmark: Benchmark, contender: str) -> str:
        """Write what one tool is, its strengths, its gaps and when to choose it.

        Args:
            benchmark (Benchmark): The benchmark.
            contender (str): The id of the contender.

        Returns:
            str: The section, empty when the contender has no profile.

        Raises:
            ValueError: If the contender is unknown.
        """
        self.guide.contender(benchmark, contender)
        profile = benchmark.profile(contender)
        if profile is None:
            return ""
        parts = [
            f"**What it is.** {self.guide.flat(profile.what)}",
            "**Strengths.**",
            self._bullets(profile.strengths),
            "**Gaps.**",
            self._bullets(profile.gaps),
            f"**When to choose it.** {self.guide.flat(profile.choose_when)}",
            f"Read in: {self.citations(profile.sources)}.",
        ]
        return "\n\n".join(parts)
