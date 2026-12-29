from __future__ import annotations

import os
from pathlib import Path
from typing import ClassVar, Dict

import pytest

from tests.layout.documentation.benchmark.check import BenchmarkCheck
from tests.layout.documentation.benchmark.render.page.page import BenchmarkPage
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class TestBenchmarkRender:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    CLEAN: ClassVar[Path] = Path(__file__).resolve().parent / "fixture" / "clean"

    def _render_clean(self, root: Path) -> Dict[str, bytes]:
        folder = root / BenchmarkCheck.FOLDER
        targets = {
            "benchmark.yaml.txt": folder / BenchmarkCheck.DATA,
            "index.md.txt": folder / BenchmarkPage.PAGE,
            "result.md.txt": root / BenchmarkCheck.RESULT,
        }
        for name, target in targets.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((self.CLEAN / name).read_bytes())
        benchmark = BenchmarkFile(folder / BenchmarkCheck.DATA).read()
        written = BenchmarkPage().write(folder, benchmark, HeadToHeadResult(root / BenchmarkCheck.RESULT))
        return {path.relative_to(root).as_posix(): path.read_bytes() for path in written}

    @pytest.mark.skipif(
        os.environ.get("HSCAFFOLD_BENCHMARK_RENDER") != "1",
        reason="Set HSCAFFOLD_BENCHMARK_RENDER=1 to rewrite the published benchmark page and its charts.",
    )
    def test_the_published_page_and_charts_are_rewritten_from_the_data(self) -> None:
        folder = self.ROOT / BenchmarkCheck.FOLDER
        benchmark = BenchmarkFile(folder / BenchmarkCheck.DATA).read()
        result = HeadToHeadResult(self.ROOT / BenchmarkCheck.RESULT)

        BenchmarkPage().write(folder, benchmark, result)

        assert BenchmarkPage().stale(folder, benchmark, result) == []

    def test_rendering_the_same_data_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        first = self._render_clean(tmp_path / "first")
        second = self._render_clean(tmp_path / "second")

        assert first
        assert first == second
