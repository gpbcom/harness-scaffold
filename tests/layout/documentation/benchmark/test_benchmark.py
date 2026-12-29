from __future__ import annotations

import subprocess
from pathlib import Path
from typing import ClassVar, Optional, Tuple

import pytest

from tests.layout.documentation.benchmark.check import BenchmarkCheck
from tests.layout.documentation.benchmark.render.page.page import BenchmarkPage
from tests.layout.documentation.benchmark.render.table.table import BenchmarkTable
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class TestBenchmarkCheck:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    FIXTURE: ClassVar[Path] = Path(__file__).resolve().parent / "fixture"
    WRITTEN_OVER: ClassVar[Tuple[str, ...]] = ("schema", "table", "chart")
    CONTENDERS: ClassVar[Tuple[str, ...]] = (
        "bmad",
        "spec-kit",
        "openspec",
        "gsd-core",
        "kiro",
        "superpowers",
        "ruflo",
        "task-master",
        "claude-code",
    )

    def _put(self, source: Path, target: Path) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    def _copy_clean(self, root: Path) -> None:
        clean = self.FIXTURE / "clean"
        folder = root / BenchmarkCheck.FOLDER
        self._put(clean / "benchmark.yaml.txt", folder / BenchmarkCheck.DATA)
        self._put(clean / "index.md.txt", folder / BenchmarkPage.PAGE)
        self._put(clean / "result.md.txt", root / BenchmarkCheck.RESULT)
        (root / ".gitignore").write_text("notes/\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)

    def _edit_block(self, edit: Path, page: Path) -> None:
        block = edit.read_text(encoding="utf-8").strip()
        name = next(name for name in BenchmarkPage.BLOCKS if BenchmarkPage.BEGIN.format(name=name) in block)
        text = page.read_text(encoding="utf-8")
        end = BenchmarkPage.END.format(name=name)
        before = text[: text.index(BenchmarkPage.BEGIN.format(name=name))]
        after = text[text.index(end) + len(end) :]
        page.write_text(before + block + after, encoding="utf-8")

    def _overlay(self, case: str, folder: Path) -> None:
        source = self.FIXTURE / case
        for fixture in sorted(source.rglob("*.txt")):
            target = folder / fixture.relative_to(source).with_suffix("")
            if case == "table":
                self._edit_block(fixture, target)
            else:
                self._put(fixture, target)

    def _render(self, root: Path) -> None:
        folder = root / BenchmarkCheck.FOLDER
        benchmark = BenchmarkFile(folder / BenchmarkCheck.DATA).read()
        BenchmarkPage().write(folder, benchmark, HeadToHeadResult(root / BenchmarkCheck.RESULT))

    def _apply(self, root: Path, case: Optional[str]) -> None:
        self._copy_clean(root)
        folder = root / BenchmarkCheck.FOLDER
        if case is not None and case not in self.WRITTEN_OVER:
            self._overlay(case, folder)
        if case != "schema":
            self._render(root)
        if case in self.WRITTEN_OVER:
            self._overlay(case, folder)

    def _published(self, heading: str) -> str:
        page = self.ROOT / BenchmarkCheck.FOLDER / BenchmarkPage.PAGE
        return " ".join(BenchmarkPage().section(page.read_text(encoding="utf-8"), heading).split())

    def _published_block(self, name: str) -> str:
        page = self.ROOT / BenchmarkCheck.FOLDER / BenchmarkPage.PAGE
        return BenchmarkPage().blocks(page.read_text(encoding="utf-8"))[name]

    def test_the_clean_set_has_no_problem(self, tmp_path: Path) -> None:
        self._apply(tmp_path, None)

        assert BenchmarkCheck(tmp_path).problems() == []

    @pytest.mark.parametrize(
        ("case", "prefix"),
        [
            ("schema", "schema: "),
            ("source", "source: bmad/approval-gates"),
            ("date", "date: kiro/ai-tool-reach"),
            ("late", "late: kiro/ai-tool-reach"),
            ("evidence", "evidence: harness-scaffold/approval-gates"),
            ("measure", "measure: bmad/tokens"),
            ("table", "stale: coming-next"),
            ("chart", "stale: chart/matrix.svg"),
            ("section", "section: "),
            ("only", "only: line "),
            ("fit", "fit: ai-tool-reach"),
            ("link", "link: ../../notes/private.md"),
            ("prose", "prose: line "),
            ("claim", "claim: docs/benchmark/index.md:"),
        ],
    )
    def test_a_broken_set_has_exactly_the_problem_of_its_rule(self, tmp_path: Path, case: str, prefix: str) -> None:
        self._apply(tmp_path, case)

        problems = BenchmarkCheck(tmp_path).problems()

        assert len(problems) == 1, problems
        assert problems[0].startswith(prefix), problems

    def test_the_published_page_passes(self) -> None:
        assert BenchmarkCheck(self.ROOT).problems() == []

    def test_the_header_states_the_date_read_and_the_version_scored(self) -> None:
        benchmark = BenchmarkFile(self.ROOT / BenchmarkCheck.FOLDER / BenchmarkCheck.DATA).read()

        header = self._published_block("figures")

        assert f"Sources read on {benchmark.date.isoformat()}." in header
        assert f"Version scored: {benchmark.engine_version}." in header

    def test_the_matrix_scores_its_nine_contenders(self) -> None:
        benchmark = BenchmarkFile(self.ROOT / BenchmarkCheck.FOLDER / BenchmarkCheck.DATA).read()
        scored = {contender.id: contender.name for contender in benchmark.scored() if contender.id != benchmark.engine}

        matrix = self._published_block("matrix")

        assert set(scored) == set(self.CONTENDERS)
        header = next(line for line in matrix.splitlines() if line.startswith("| Criterion |"))
        columns = [column.strip() for column in header.split("|")]
        assert set(scored.values()) <= set(columns)

    def test_the_method_gives_the_symbols_in_their_order(self) -> None:
        method = self._published("The method")

        position = 0
        for symbol in ("✅", "🔌", "🟡", "❌", "❔", "➖"):
            assert symbol in method[position:], symbol
            position = method.index(symbol, position) + 1

    @pytest.mark.parametrize(
        "words",
        [
            "stricter",
            "judgement",
            "limit",
            "not run",
            "AI assistant",
            "HSCAFFOLD_BENCHMARK_FULL=1",
            "uv run pytest tests/e2e/benchmark/test_full.py",
        ],
    )
    def test_the_method_states(self, words: str) -> None:
        assert words.casefold() in self._published("The method").casefold()

    @pytest.mark.parametrize(
        "words", ["uv tool install harness-scaffold", "](../manual/index.md)", "](../manual/install.md)"]
    )
    def test_the_call_to_install_shows_the_command_and_the_manual(self, words: str) -> None:
        assert words in self._published("Install Harness-Scaffold")

    def test_a_stand_in_result_is_shown_as_pending(self, tmp_path: Path) -> None:
        self._apply(tmp_path, None)
        page = tmp_path / BenchmarkCheck.FOLDER / BenchmarkPage.PAGE

        head_to_head = BenchmarkPage().blocks(page.read_text(encoding="utf-8"))["head-to-head"]

        assert HeadToHeadResult(tmp_path / BenchmarkCheck.RESULT).pending()
        assert BenchmarkTable.PENDING in head_to_head
