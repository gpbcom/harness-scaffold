from __future__ import annotations

import json
from pathlib import Path

from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.github.board.state.board_state import BoardState
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths
from tests.harness.board.test_board_move import board_state
from tests.harness.roadmap_gantt.helpers import make_roadmap_repo


def a_config(tmp_path: Path) -> BoardConfig:
    repo = make_roadmap_repo(tmp_path)
    board_state(repo, {})
    return BoardConfig(RoadmapPaths(repo))


def write_cache(config: BoardConfig, cache: JsonTypes.Object) -> None:
    config.cache_dir.mkdir(parents=True, exist_ok=True)
    config.items.write_text(json.dumps(cache), encoding="utf-8")


class TestBoardState:
    def test_pending_is_empty_with_no_local_cache(self, tmp_path: Path) -> None:
        assert BoardState(a_config(tmp_path)).pending == {}

    def test_pending_is_empty_with_a_cache_written_before_it_existed(self, tmp_path: Path) -> None:
        config = a_config(tmp_path)
        write_cache(config, {"items": {"T1.01": "ready"}, "closed": ["T0.01"]})
        assert BoardState(config).pending == {}

    def test_pending_reads_the_key_of_the_local_cache(self, tmp_path: Path) -> None:
        config = a_config(tmp_path)
        write_cache(config, {"items": {}, "closed": [], "pending": {"T1.02": "ready"}})
        assert BoardState(config).pending == {"T1.02": "ready"}

    def test_a_pending_entry_is_saved_and_read_back_by_a_new_state(self, tmp_path: Path) -> None:
        config = a_config(tmp_path)
        state = BoardState(config)
        state.pending["T1.02"] = "ready"
        state.save()
        assert json.loads(config.items.read_text(encoding="utf-8"))["pending"] == {"T1.02": "ready"}
        assert BoardState(config).pending == {"T1.02": "ready"}

    def test_the_tracked_file_never_holds_pending(self, tmp_path: Path) -> None:
        config = a_config(tmp_path)
        state = BoardState(config)
        state.save()
        plain = config.state_file.read_text(encoding="utf-8")
        state.pending["T1.02"] = "ready"
        state.save()
        tracked = config.state_file.read_text(encoding="utf-8")
        assert tracked == plain
        assert "pending" not in json.loads(tracked)

    def test_emptying_pending_leaves_an_empty_key_in_the_cache(self, tmp_path: Path) -> None:
        config = a_config(tmp_path)
        write_cache(config, {"items": {}, "closed": [], "pending": {"T1.02": "ready"}})
        state = BoardState(config)
        state.pending.clear()
        state.save()
        assert json.loads(config.items.read_text(encoding="utf-8"))["pending"] == {}

    def test_the_items_and_closed_keys_of_the_cache_are_kept(self, tmp_path: Path) -> None:
        config = a_config(tmp_path)
        write_cache(config, {"items": {"T1.01": "running"}, "closed": ["T0.01"]})
        state = BoardState(config)
        state.pending["T1.02"] = "ready"
        state.save()
        cache = json.loads(config.items.read_text(encoding="utf-8"))
        assert cache["items"] == {"T1.01": "running"}
        assert cache["closed"] == ["T0.01"]

    def test_a_reader_never_sees_a_file_half_written(self, tmp_path: Path) -> None:
        config = a_config(tmp_path)
        state = BoardState(config)
        state.save()
        state.write_cache({"T1.01": "ready"}, {})
        files = [config.state_file, config.items, config.cache]
        before = [path.read_text(encoding="utf-8") for path in files]
        opened = [path.open(encoding="utf-8") for path in files]
        state.pending["T1.02"] = "ready"
        state.save()
        state.write_cache({"T1.01": "done"}, {})
        assert [reader.read() for reader in opened] == before
        assert json.loads(config.items.read_text(encoding="utf-8"))["pending"] == {"T1.02": "ready"}
        assert not [path for folder in {path.parent for path in files} for path in folder.glob(".*.tmp")]
        for reader in opened:
            reader.close()
