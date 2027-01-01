from __future__ import annotations

# Standard library imports
import datetime
import re
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import pytest

# First-party imports
from tests.ci.release.benchmark.check import ReleaseBenchmarkCheck
from tests.ci.release.benchmark.stand_in_probe import StandInProbe
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class TestReleaseBenchmarkCheck:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    DATA: ClassVar[str] = "docs/benchmark/benchmark.yaml"
    VERSION: ClassVar[str] = "1.0.0"
    OTHER_VERSION: ClassVar[str] = "0.9.0"
    # Late enough that every date below stays after the day the real sources were read, which the schema requires.
    RELEASED: ClassVar[datetime.date] = datetime.date(2027, 6, 30)

    ############################
    # Internal Helpers Methods #
    ############################

    def _data(self, root: Path, age_days: int = 0, version: str = VERSION) -> Path:
        dated = self.RELEASED - datetime.timedelta(days=age_days)
        text = (self.ROOT / self.DATA).read_text(encoding="utf-8")
        text, dates = re.subn(r"(?m)^date:.*$", f"date: {dated.isoformat()}", text)
        text, versions = re.subn(r"(?m)^engine-version:.*$", f"engine-version: {version}", text)
        assert (dates, versions) == (1, 1)
        path = root / self.DATA
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _urls(self, path: Path) -> List[str]:
        return [source.url for source in BenchmarkFile(path).read().every_source()]

    def _problems(self, root: Path, probe: StandInProbe) -> List[str]:
        return ReleaseBenchmarkCheck(root, self.VERSION, self.RELEASED, probe).problems()

    ############################
    # Publicly Exposed Methods #
    ############################

    @pytest.mark.parametrize("age_days", [0, 90])
    def test_a_recent_page_of_the_released_version_with_answering_sources_has_no_problem(
        self, tmp_path: Path, age_days: int
    ) -> None:
        self._data(tmp_path, age_days=age_days)

        assert self._problems(tmp_path, StandInProbe([])) == []

    @pytest.mark.parametrize("age_days", [91, 120])
    def test_a_page_older_than_90_days_gives_one_date_problem(self, tmp_path: Path, age_days: int) -> None:
        self._data(tmp_path, age_days=age_days)

        problems = self._problems(tmp_path, StandInProbe([]))

        assert len(problems) == 1
        assert problems[0].startswith("date: ")
        assert (self.RELEASED - datetime.timedelta(days=age_days)).isoformat() in problems[0]
        assert self.RELEASED.isoformat() in problems[0]
        assert f"{age_days} days" in problems[0]

    def test_a_page_scoring_another_version_gives_one_version_problem(self, tmp_path: Path) -> None:
        self._data(tmp_path, version=self.OTHER_VERSION)

        problems = self._problems(tmp_path, StandInProbe([]))

        assert len(problems) == 1
        assert problems[0].startswith("version: ")
        assert self.OTHER_VERSION in problems[0]
        assert self.VERSION in problems[0]

    def test_a_silent_source_gives_one_source_problem_naming_its_url_and_3_tries(self, tmp_path: Path) -> None:
        url = self._urls(self._data(tmp_path))[0]

        problems = self._problems(tmp_path, StandInProbe([url]))

        assert len(problems) == 1
        assert problems[0].startswith("source: ")
        assert url in problems[0]
        assert "3 tries" in problems[0]

    def test_every_source_of_the_benchmark_is_asked_about(self, tmp_path: Path) -> None:
        urls = self._urls(self._data(tmp_path))
        probe = StandInProbe([])

        self._problems(tmp_path, probe)

        assert set(probe.asked) == set(urls)

    def test_all_three_problems_come_in_the_order_date_version_source(self, tmp_path: Path) -> None:
        url = self._urls(self._data(tmp_path, age_days=91, version=self.OTHER_VERSION))[0]

        problems = self._problems(tmp_path, StandInProbe([url]))

        assert [problem.split(" ", 1)[0] for problem in problems] == ["date:", "version:", "source:"]

    @pytest.mark.parametrize(
        "content",
        [None, "date: [unclosed\n", "date: 2027-06-30\n", "- no mapping\n"],
        ids=["missing", "no-yaml", "missing-keys", "no-mapping"],
    )
    def test_a_missing_or_broken_data_file_gives_one_schema_problem(
        self, tmp_path: Path, content: Optional[str]
    ) -> None:
        if content is not None:
            path = tmp_path / self.DATA
            path.parent.mkdir(parents=True)
            path.write_text(content, encoding="utf-8")

        problems = self._problems(tmp_path, StandInProbe([]))

        assert len(problems) == 1
        assert problems[0].startswith("schema: ")
