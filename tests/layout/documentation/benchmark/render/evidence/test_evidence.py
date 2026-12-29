from __future__ import annotations

# Standard library imports
from datetime import date
from typing import List

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.section.figure import Figure
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.evidence.evidence import EvidenceTable


class TestEvidenceTable:
    def _benchmark(self, figures: List[Figure]) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={},
            criteria=[],
            contenders=[],
            cells=[],
            coming_next=[],
            evidence=figures,
        )

    def test_the_figures_are_one_table_in_file_order_with_their_sources(self) -> None:
        figures = [
            Figure(
                id="tokens",
                label="Tokens | a month",
                value="1.24 billion",
                basis="Measured on one project\nin November 2026.",
                sources=[
                    Source(url="https://example.com/a", read=date(2026, 11, 3), vendor=False),
                    Source(url="https://example.com/b", read=date(2026, 11, 4), vendor=False),
                ],
            ),
            Figure(id="agents", label="Agents", value="8", basis="The plan's limit.", sources=[]),
        ]
        assert EvidenceTable().evidence(self._benchmark(figures)) == (
            "| Figure | Value | Basis |\n"
            "| --- | --- | --- |\n"
            "| Tokens \\| a month | 1.24 billion | Measured on one project in November 2026. "
            "[https://example.com/a](https://example.com/a), read 2026-11-03; "
            "[https://example.com/b](https://example.com/b), read 2026-11-04 |\n"
            "| Agents | 8 | The plan's limit. |"
        )

    def test_no_figure_gives_a_sentence(self) -> None:
        assert EvidenceTable().evidence(self._benchmark([])) == "No figure is listed."
