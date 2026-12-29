from __future__ import annotations

# Standard library imports
from datetime import date
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.rule.evidence.evidence import CellEvidence


class TestCellEvidence:
    def _source(self, read: Optional[date] = date(2026, 12, 1), url: str = "https://example.com/a") -> Source:
        return Source(url=url, read=read, vendor=False)

    def _contender(self, identifier: str, sources: List[Source], version: str = "1.0") -> Contender:
        return Contender(
            id=identifier,
            name=identifier,
            maker="maker",
            version=version,
            summary="summary",
            scored=True,
            sources=sources,
        )

    def _cell(
        self,
        contender: str,
        sources: List[Source],
        criterion: str = "spec-ids",
        score: str = "✅",
        evidence: Optional[str] = None,
        judgement: bool = False,
    ) -> Cell:
        return Cell(
            contender=contender,
            criterion=criterion,
            score=score,
            words="words",
            sources=sources,
            evidence=evidence,
            judgement=judgement,
            value=None,
        )

    def _benchmark(self, contenders: List[Contender], cells: List[Cell]) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={"flow": "Flow"},
            criteria=[Criterion(id="spec-ids", title="Specifications with IDs", group="flow", head_to_head=None)],
            contenders=contenders,
            cells=cells,
            coming_next=[],
        )

    def _repository(self, root: Path) -> Path:
        for name in ("docs/technical/page.md", "docs/technical/README.md", "outside.md", "src/code.py"):
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text("proof\n", encoding="utf-8")
        folder = root / "docs" / "benchmark"
        folder.mkdir()
        return folder

    def _unproven(self, folder: Path, evidence: str, score: str = "✅", judgement: bool = False) -> List[str]:
        cell = self._cell("harness-scaffold", [], score=score, evidence=evidence, judgement=judgement)
        benchmark = self._benchmark([self._contender("harness-scaffold", [])], [cell])
        return CellEvidence().unproven(benchmark, folder)

    def test_a_contender_without_a_source_and_its_unsourced_cell_are_reported_in_order(self) -> None:
        benchmark = self._benchmark(
            [self._contender("harness-scaffold", [], version=""), self._contender("bmad", [])],
            [self._cell("harness-scaffold", []), self._cell("bmad", [])],
        )
        assert CellEvidence().unsourced(benchmark) == ["bmad/spec-ids", "contender bmad"]

    def test_a_contender_with_an_empty_version_is_unsourced(self) -> None:
        benchmark = self._benchmark([self._contender("bmad", [self._source()], version="")], [])
        assert CellEvidence().unsourced(benchmark) == ["contender bmad"]

    def test_sourced_contenders_and_cells_are_not_reported(self) -> None:
        benchmark = self._benchmark([self._contender("bmad", [self._source()])], [self._cell("bmad", [self._source()])])
        assert CellEvidence().unsourced(benchmark) == []

    def test_a_source_without_a_date_is_reported_with_its_owner(self) -> None:
        benchmark = self._benchmark(
            [self._contender("bmad", [self._source(None, "https://example.com/b")])],
            [self._cell("bmad", [self._source(), self._source(None, "https://example.com/c")])],
        )
        assert CellEvidence().undated(benchmark) == [
            "bmad/spec-ids https://example.com/c",
            "contender bmad https://example.com/b",
        ]

    def test_a_source_read_after_the_date_of_the_page_is_late(self) -> None:
        late = self._source(date(2026, 12, 2), "https://example.com/late")
        benchmark = self._benchmark([self._contender("bmad", [late])], [self._cell("bmad", [late])])
        assert CellEvidence().late(benchmark) == [
            "bmad/spec-ids https://example.com/late",
            "contender bmad https://example.com/late",
        ]

    def test_a_source_read_on_the_day_of_the_page_or_undated_is_not_late(self) -> None:
        sources = [self._source(date(2026, 12, 1)), self._source(None)]
        benchmark = self._benchmark([self._contender("bmad", sources)], [self._cell("bmad", sources)])
        assert CellEvidence().late(benchmark) == []

    @pytest.mark.parametrize(
        ("score", "evidence", "judgement"),
        [
            ("✅", None, False),
            ("✅", "../missing.md", False),
            ("✅", "../missing.md#part", False),
            ("✅", "../proof.md", True),
            ("❌", "../proof.md", True),
        ],
    )
    def test_an_engine_cell_without_proof_is_reported(
        self, tmp_path: Path, score: str, evidence: Optional[str], judgement: bool
    ) -> None:
        folder = tmp_path / "benchmark"
        folder.mkdir()
        (tmp_path / "proof.md").write_text("proof\n", encoding="utf-8")
        cell = self._cell("harness-scaffold", [], score=score, evidence=evidence, judgement=judgement)
        benchmark = self._benchmark([self._contender("harness-scaffold", [])], [cell])
        assert CellEvidence().unproven(benchmark, folder) == ["harness-scaffold/spec-ids"]

    @pytest.mark.parametrize(
        ("score", "evidence", "judgement"),
        [("✅", "../proof.md", False), ("✅", "../proof.md#part", False), ("🟡", "../proof.md", True)],
    )
    def test_an_engine_cell_with_resolving_evidence_passes(
        self, tmp_path: Path, score: str, evidence: str, judgement: bool
    ) -> None:
        folder = tmp_path / "benchmark"
        folder.mkdir()
        (tmp_path / "proof.md").write_text("proof\n", encoding="utf-8")
        cell = self._cell("harness-scaffold", [], score=score, evidence=evidence, judgement=judgement)
        benchmark = self._benchmark([self._contender("harness-scaffold", [])], [cell])
        assert CellEvidence().unproven(benchmark, folder) == []

    @pytest.mark.parametrize(
        "evidence",
        ["../technical/README.md", "../technical/README.md#part", "../../outside.md", "../technical"],
    )
    def test_evidence_the_site_does_not_publish_is_reported(self, tmp_path: Path, evidence: str) -> None:
        assert self._unproven(self._repository(tmp_path), evidence) == ["harness-scaffold/spec-ids"]

    @pytest.mark.parametrize(
        ("path", "score", "judgement"),
        [
            ("src/code.py", "✅", False),
            ("src/code.py#L1", "✅", False),
            ("docs/technical/README.md", "✅", False),
            ("outside.md", "🟡", True),
        ],
    )
    def test_the_repository_address_of_an_existing_path_passes(
        self, tmp_path: Path, path: str, score: str, judgement: bool
    ) -> None:
        folder = self._repository(tmp_path)
        assert self._unproven(folder, CellEvidence.REPOSITORY + path, score, judgement) == []

    @pytest.mark.parametrize(
        ("path", "score", "judgement"),
        [("src/missing.py", "✅", False), ("src/code.py", "✅", True)],
    )
    def test_a_repository_address_that_proves_nothing_is_reported(
        self, tmp_path: Path, path: str, score: str, judgement: bool
    ) -> None:
        folder = self._repository(tmp_path)
        evidence = CellEvidence.REPOSITORY + path
        assert self._unproven(folder, evidence, score, judgement) == ["harness-scaffold/spec-ids"]

    def test_an_address_of_another_host_is_reported(self, tmp_path: Path) -> None:
        evidence = "https://example.com/gpbcom/harness-scaffold/blob/develop/src/code.py"
        assert self._unproven(self._repository(tmp_path), evidence) == ["harness-scaffold/spec-ids"]

    def test_a_cell_of_another_contender_needs_no_evidence(self, tmp_path: Path) -> None:
        benchmark = self._benchmark([self._contender("bmad", [])], [self._cell("bmad", [])])
        assert CellEvidence().unproven(benchmark, tmp_path) == []
