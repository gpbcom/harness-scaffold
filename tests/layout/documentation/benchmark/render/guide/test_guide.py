from __future__ import annotations

# Standard library imports
from datetime import date
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.section.combination import Combination
from tests.layout.documentation.benchmark.data.section.context import Context
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.guide.guide import ToolGuide


class TestToolGuide:
    def _contender(self, identifier: str, name: str, urls: List[str]) -> Contender:
        return Contender(
            id=identifier,
            name=name,
            maker="maker",
            version="1.0",
            summary="summary",
            scored=True,
            sources=[Source(url=url, read=date(2026, 11, 3), vendor=False) for url in urls],
        )

    def _benchmark(self, contexts: List[Context], combinations: List[Combination]) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={},
            criteria=[],
            contenders=[
                self._contender("harness-scaffold", "Harness-Scaffold", []),
                self._contender("bmad", "BMAD Method", ["https://example.com/bmad", "https://example.com/more"]),
                self._contender("openspec", "OpenSpec", ["https://example.com/openspec"]),
            ],
            cells=[],
            coming_next=[],
            contexts=contexts,
            combinations=combinations,
        )

    @pytest.mark.parametrize(
        ("contender", "expected"),
        [
            ("bmad", "[BMAD Method](https://example.com/bmad)"),
            ("harness-scaffold", "Harness-Scaffold"),
        ],
    )
    def test_a_link_goes_to_the_first_source_or_is_the_bare_name(self, contender: str, expected: str) -> None:
        assert ToolGuide().link(self._benchmark([], []), contender) == expected

    def test_a_link_to_an_unknown_contender_is_refused(self) -> None:
        with pytest.raises(ValueError, match="nobody"):
            ToolGuide().link(self._benchmark([], []), "nobody")

    def test_the_contexts_are_one_table_in_file_order(self) -> None:
        contexts = [
            Context(
                context="A large team | many roles",
                use=["openspec", "bmad"],
                why="Roles\nare shared.",
                engine="It adds gates.",
                sources=[],
            ),
            Context(
                context="A solo developer",
                use=["harness-scaffold"],
                why="Little ceremony.",
                engine="It fits.",
                sources=[],
            ),
        ]
        assert ToolGuide().contexts(self._benchmark(contexts, [])) == (
            "| Context | Use | Why | Where Harness-Scaffold stands |\n"
            "| --- | --- | --- | --- |\n"
            "| A large team \\| many roles | [OpenSpec](https://example.com/openspec), "
            "[BMAD Method](https://example.com/bmad) | Roles are shared. | It adds gates. |\n"
            "| A solo developer | Harness-Scaffold | Little ceremony. | It fits. |"
        )

    def test_the_combinations_are_one_table_in_file_order(self) -> None:
        combinations = [
            Combination(
                title="Specify | then run",
                tools=["openspec", "harness-scaffold"],
                how="Specify first,\nthen run.",
                why="Each does one thing.",
                sources=[],
            ),
            Combination(title="Roles", tools=["bmad"], how="Alone.", why="Enough.", sources=[]),
        ]
        assert ToolGuide().combinations(self._benchmark([], combinations)) == (
            "| Combination | Tools | How | Why |\n"
            "| --- | --- | --- | --- |\n"
            "| Specify \\| then run | [OpenSpec](https://example.com/openspec), Harness-Scaffold "
            "| Specify first, then run. | Each does one thing. |\n"
            "| Roles | [BMAD Method](https://example.com/bmad) | Alone. | Enough. |"
        )

    def test_no_context_gives_a_sentence(self) -> None:
        assert ToolGuide().contexts(self._benchmark([], [])) == "No context is listed."

    def test_no_combination_gives_a_sentence(self) -> None:
        assert ToolGuide().combinations(self._benchmark([], [])) == "No combination is listed."
