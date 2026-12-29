from __future__ import annotations

# Standard library imports
from datetime import date
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.section.profile import Profile
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.profile.profile import ToolProfile


class TestToolProfile:
    def _contender(self, identifier: str, name: str) -> Contender:
        return Contender(
            id=identifier, name=name, maker="maker", version="1.0", summary="summary", scored=True, sources=[]
        )

    def _benchmark(self, sources: List[Source]) -> Benchmark:
        profile = Profile(
            contender="bmad",
            what="An agile method with agent roles.",
            strengths=["Rich roles.", "Large community."],
            gaps=["No approval gate.", "Long documents."],
            choose_when="A team wants roles.",
            sources=sources,
        )
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={},
            criteria=[],
            contenders=[
                self._contender("harness-scaffold", "Harness-Scaffold"),
                self._contender("bmad", "BMAD Method"),
                self._contender("openspec", "OpenSpec"),
            ],
            cells=[],
            coming_next=[],
            profiles=[profile],
        )

    def test_a_full_profile_is_one_section_with_its_sources(self) -> None:
        benchmark = self._benchmark(
            [
                Source(url="https://example.com/docs", read=date(2026, 11, 3), vendor=True),
                Source(url="https://example.org/review", read=date(2026, 11, 4), vendor=False),
            ]
        )
        assert ToolProfile().describe(benchmark, "bmad") == (
            "**What it is.** An agile method with agent roles.\n"
            "\n"
            "**Strengths.**\n"
            "\n"
            "- Rich roles.\n"
            "- Large community.\n"
            "\n"
            "**Gaps.**\n"
            "\n"
            "- No approval gate.\n"
            "- Long documents.\n"
            "\n"
            "**When to choose it.** A team wants roles.\n"
            "\n"
            "Read in: [https://example.com/docs](https://example.com/docs), read 2026-11-03 (vendor); "
            "[https://example.org/review](https://example.org/review), read 2026-11-04."
        )

    @pytest.mark.parametrize(("vendor", "mark"), [(True, " (vendor)"), (False, "")])
    def test_only_a_vendor_source_is_marked(self, vendor: bool, mark: str) -> None:
        benchmark = self._benchmark([Source(url="https://example.com/a", read=date(2026, 11, 3), vendor=vendor)])
        last = ToolProfile().describe(benchmark, "bmad").split("\n")[-1]
        assert last == f"Read in: [https://example.com/a](https://example.com/a), read 2026-11-03{mark}."

    @pytest.mark.parametrize("contender", ["openspec", "harness-scaffold"])
    def test_a_tool_with_no_profile_gives_an_empty_text(self, contender: str) -> None:
        assert ToolProfile().describe(self._benchmark([]), contender) == ""

    def test_an_unknown_contender_is_refused(self) -> None:
        with pytest.raises(ValueError, match="nobody"):
            ToolProfile().describe(self._benchmark([]), "nobody")
