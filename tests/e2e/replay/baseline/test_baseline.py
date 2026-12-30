from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.baseline.baseline import ReplayBaseline
from tests.e2e.replay.baseline.record import BaselineRecord


class TestReplayBaseline:
    def _spread(self, sample: str, measure: str) -> MeasureSpread:
        return MeasureSpread(
            contender="harness-scaffold", sample=sample, measure=measure, median=12.5, low=10.5, high=14.5, runs=3
        )

    def _record(self) -> BaselineRecord:
        spreads = [
            self._spread("archive", "cost-usd"),
            self._spread("archive", "tokens"),
            self._spread("reading", "minutes"),
        ]
        return BaselineRecord(release="1.2.0", mode="full", cost_usd=3.25, spreads=spreads)

    def _data(self) -> Dict[str, JsonValue]:
        return {"release": "1.2.0", "mode": "full", "cost-usd": 3.25, "spreads": []}

    def _file(self, folder: Path, text: str) -> Path:
        path = folder / "baseline.json"
        path.write_text(text, encoding="utf-8")
        return path

    def _refused(self, path: Path) -> None:
        with pytest.raises(ValueError, match=re.escape(str(path))):
            ReplayBaseline(path).read()

    def test_a_written_record_with_spreads_is_read_back_unchanged(self, tmp_path: Path) -> None:
        baseline = ReplayBaseline(tmp_path / "baseline.json")
        written = baseline.write(self._record())
        assert written == baseline.path == tmp_path / "baseline.json"
        assert baseline.read() == self._record()
        assert baseline.pending() is False

    def test_writing_creates_the_parent_folder(self, tmp_path: Path) -> None:
        target = tmp_path / "docs" / "head-to-head" / "baseline.json"
        assert ReplayBaseline(target).write(self._record()) == target
        assert target.is_file()

    def test_the_json_has_kebab_case_keys_an_indent_of_two_and_a_final_newline(self, tmp_path: Path) -> None:
        path = ReplayBaseline(tmp_path / "baseline.json").write(self._record())
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)
        assert text == json.dumps(data, indent=2) + "\n"
        assert set(data) == {"release", "mode", "cost-usd", "spreads"}
        assert (data["release"], data["mode"], data["cost-usd"]) == ("1.2.0", "full", 3.25)
        assert data["spreads"][0] == {
            "contender": "harness-scaffold",
            "sample": "archive",
            "measure": "cost-usd",
            "median": 12.5,
            "low": 10.5,
            "high": 14.5,
            "runs": 3,
        }

    def test_the_spreads_are_written_sorted_by_sample_then_measure(self, tmp_path: Path) -> None:
        spreads: List[MeasureSpread] = list(reversed(self._record().spreads))
        path = ReplayBaseline(tmp_path / "baseline.json").write(self._record()._replace(spreads=spreads))
        data = json.loads(path.read_text(encoding="utf-8"))
        assert [(spread["sample"], spread["measure"]) for spread in data["spreads"]] == [
            ("archive", "cost-usd"),
            ("archive", "tokens"),
            ("reading", "minutes"),
        ]

    def test_the_shipped_baseline_is_pending_with_no_release_cost_or_spread(self) -> None:
        baseline = ReplayBaseline()
        root = Path(__file__).resolve().parents[4]
        assert baseline.path == ReplayBaseline.PATH == root / "docs" / "head-to-head" / "baseline.json"
        assert baseline.read() == BaselineRecord(release="unreleased", mode="pending", cost_usd=0.0, spreads=[])
        assert baseline.pending() is True

    def test_a_missing_file_is_refused_by_its_path(self, tmp_path: Path) -> None:
        self._refused(tmp_path / "absent.json")

    @pytest.mark.parametrize("text", ["not json", "[]", "3", '"pending"', "null"])
    def test_a_file_that_is_no_json_mapping_is_refused_by_its_path(self, tmp_path: Path, text: str) -> None:
        self._refused(self._file(tmp_path, text))

    @pytest.mark.parametrize("key", ["release", "mode", "cost-usd", "spreads"])
    def test_a_missing_key_is_refused_by_the_path(self, tmp_path: Path, key: str) -> None:
        data = self._data()
        del data[key]
        self._refused(self._file(tmp_path, json.dumps(data)))

    def test_an_extra_key_is_refused_by_the_path(self, tmp_path: Path) -> None:
        data = self._data()
        data["extra"] = "value"
        self._refused(self._file(tmp_path, json.dumps(data)))

    def test_an_unknown_mode_is_refused_on_reading_by_the_path(self, tmp_path: Path) -> None:
        data = self._data()
        data["mode"] = "paid"
        self._refused(self._file(tmp_path, json.dumps(data)))

    def test_an_unknown_mode_is_refused_on_writing(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            ReplayBaseline(tmp_path / "baseline.json").write(self._record()._replace(mode="paid"))
