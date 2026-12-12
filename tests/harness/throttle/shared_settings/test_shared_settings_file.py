from __future__ import annotations

# Standard library imports
import hashlib
import json
import logging
from dataclasses import replace
from pathlib import Path
from typing import Dict, List, Optional, Union

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.throttle.models.throttle_config import ThrottleConfig
from bootstrap_harness.throttle.shared_settings.shared_settings_file import SharedSettingsFile

NOW = 10_000.0
OWN = ThrottleConfig(4, 10, 60.0, 5.0, 300.0, 120.0, 600.0, 1.0)
KEYS = [
    "max_running",
    "max_starts_per_minute",
    "start_window_s",
    "backoff_first_s",
    "backoff_max_s",
    "wait_limit_s",
    "max_hold_s",
    "poll_s",
]


def _throttle(config: ThrottleConfig) -> Dict[str, float]:
    return {key: getattr(config, key) for key in KEYS}


def _write(folder: Path, name: str, seen_at: float, throttle: Dict[str, Union[bool, int, float, str]]) -> Path:
    target = folder / "settings"
    target.mkdir(parents=True, exist_ok=True)
    path = target / name
    path.write_text(json.dumps({"repository": name, "seen_at": seen_at, "throttle": throttle}), encoding="utf-8")
    return path


class TestSharedSettingsFile:
    def test_publish_writes_the_settings_under_the_hash_of_the_repository(self, tmp_path: Path) -> None:
        SharedSettingsFile().publish(tmp_path, "/repo/a", OWN, now=NOW)
        digest = hashlib.sha256(b"/repo/a").hexdigest()[:16]
        path = tmp_path / "settings" / f"{digest}.json"
        assert path.is_file()
        assert SharedSettingsFile().path(tmp_path, "/repo/a") == path
        written = json.loads(path.read_text(encoding="utf-8"))
        assert written["repository"] == "/repo/a"
        assert written["seen_at"] == NOW
        assert written["throttle"] == _throttle(OWN)
        assert list(written["throttle"]) == KEYS

    def test_publishing_again_replaces_the_file(self, tmp_path: Path) -> None:
        shared = SharedSettingsFile()
        shared.publish(tmp_path, "/repo/a", OWN, now=NOW)
        shared.publish(tmp_path, "/repo/a", replace(OWN, max_running=2), now=NOW + 5)
        files = list((tmp_path / "settings").iterdir())
        assert len(files) == 1
        written = json.loads(files[0].read_text(encoding="utf-8"))
        assert written["throttle"]["max_running"] == 2
        assert written["seen_at"] == NOW + 5

    def test_with_nothing_published_but_its_own_the_strictest_is_its_own(self, tmp_path: Path) -> None:
        shared = SharedSettingsFile()
        shared.publish(tmp_path, "/repo/a", OWN, now=NOW)
        assert shared.published(tmp_path, OWN, now=NOW) == [OWN]
        assert shared.strictest(tmp_path, OWN, now=NOW) == OWN

    def test_with_an_empty_folder_the_strictest_is_its_own_and_nothing_is_published(self, tmp_path: Path) -> None:
        shared = SharedSettingsFile()
        (tmp_path / "settings").mkdir()
        assert shared.published(tmp_path, OWN, now=NOW) == []
        assert shared.strictest(tmp_path, OWN, now=NOW) == OWN

    def test_with_no_folder_the_strictest_is_its_own_and_nothing_is_published(self, tmp_path: Path) -> None:
        shared = SharedSettingsFile()
        missing = tmp_path / "absent"
        assert shared.published(missing, OWN, now=NOW) == []
        assert shared.strictest(missing, OWN, now=NOW) == OWN

    @pytest.mark.parametrize(
        ("field", "own_value", "other_value", "expected"),
        [
            ("max_running", 4, 2, 2),
            ("max_running", 2, 4, 2),
            ("max_running", 0, 3, 3),
            ("max_running", 3, 0, 3),
            ("max_running", 0, 0, 0),
            ("max_starts_per_minute", 10, 6, 6),
            ("max_starts_per_minute", 0, 6, 6),
            ("max_starts_per_minute", 6, 0, 6),
            ("max_starts_per_minute", 0, 0, 0),
            ("start_window_s", 60.0, 120.0, 120.0),
            ("start_window_s", 120.0, 60.0, 120.0),
            ("backoff_first_s", 5.0, 9.0, 9.0),
            ("backoff_first_s", 9.0, 5.0, 9.0),
            ("backoff_max_s", 300.0, 900.0, 900.0),
            ("backoff_max_s", 900.0, 300.0, 900.0),
            ("wait_limit_s", 120.0, 30.0, 120.0),
            ("wait_limit_s", 30.0, 200.0, 30.0),
            ("max_hold_s", 600.0, 900.0, 600.0),
            ("poll_s", 1.0, 3.0, 1.0),
        ],
    )
    def test_two_repositories_agree_on_the_stricter_value_of_each_field(
        self, tmp_path: Path, field: str, own_value: float, other_value: float, expected: float
    ) -> None:
        shared = SharedSettingsFile()
        own = replace(OWN, **{field: own_value})
        other = replace(OWN, **{field: other_value})
        shared.publish(tmp_path, "/repo/a", own, now=NOW)
        shared.publish(tmp_path, "/repo/b", other, now=NOW)
        merged = shared.strictest(tmp_path, own, now=NOW)
        assert getattr(merged, field) == expected
        assert replace(merged, **{field: getattr(own, field)}) == own

    def test_a_stale_entry_is_ignored_and_left_in_place(self, tmp_path: Path) -> None:
        shared = SharedSettingsFile()
        path = _write(tmp_path, "old.json", NOW - OWN.max_hold_s - 1, _throttle(replace(OWN, max_running=1)))
        assert shared.published(tmp_path, OWN, now=NOW) == []
        assert shared.strictest(tmp_path, OWN, now=NOW) == OWN
        assert path.is_file()

    def test_an_entry_exactly_as_old_as_the_hold_is_still_used(self, tmp_path: Path) -> None:
        _write(tmp_path, "edge.json", NOW - OWN.max_hold_s, _throttle(replace(OWN, max_running=1)))
        assert SharedSettingsFile().strictest(tmp_path, OWN, now=NOW).max_running == 1

    def test_a_file_that_is_not_json_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        folder = tmp_path / "settings"
        folder.mkdir()
        (folder / "broken.json").write_text("{not json", encoding="utf-8")
        with caplog.at_level(logging.DEBUG):
            assert SharedSettingsFile().strictest(tmp_path, OWN, now=NOW) == OWN
        assert [r for r in caplog.records if r.levelno == logging.WARNING]
        assert (folder / "broken.json").is_file()

    def test_a_file_that_is_not_an_object_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        folder = tmp_path / "settings"
        folder.mkdir()
        (folder / "list.json").write_text("[1, 2]", encoding="utf-8")
        with caplog.at_level(logging.DEBUG):
            assert SharedSettingsFile().published(tmp_path, OWN, now=NOW) == []
        assert [r for r in caplog.records if r.levelno == logging.WARNING]

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            pytest.param("poll_s", None, id="a-missing-key"),
            pytest.param("max_running", True, id="a-bool"),
            pytest.param("start_window_s", "60", id="a-string"),
            pytest.param("backoff_max_s", -1, id="a-negative"),
        ],
    )
    def test_an_entry_with_a_bad_value_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, key: str, value: Optional[Union[bool, int, str]]
    ) -> None:
        throttle: Dict[str, Union[bool, int, float, str]] = dict(_throttle(replace(OWN, max_running=1)))
        if value is None:
            del throttle[key]
        else:
            throttle[key] = value
        _write(tmp_path, "bad.json", NOW, throttle)
        good = replace(OWN, max_running=3)
        _write(tmp_path, "good.json", NOW, _throttle(good))
        with caplog.at_level(logging.DEBUG):
            result: List[ThrottleConfig] = SharedSettingsFile().published(tmp_path, OWN, now=NOW)
        assert result == [good]
        assert [r for r in caplog.records if r.levelno == logging.WARNING]
        assert SharedSettingsFile().strictest(tmp_path, OWN, now=NOW).max_running == 3
