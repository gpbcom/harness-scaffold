from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.setup.state.state import SetupState
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.sequence.state.exception import (
    SESetupStateFileError,
    SESetupStateFileInvalid,
    SESetupStateFileUnparsable,
    SESetupStateFileUnreadable,
    SESetupStateFileUnwritable,
)
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile


class TestSetupStateFile:
    def a_step(self, step_id: str, order: int, state: str = "pending") -> SetupStep:
        return SetupStep.model_validate(
            {"id": step_id, "title": f"Step {order}", "order": order, "state": state, "files": []}
        )

    def a_state(self) -> SetupState:
        steps = [self.a_step("ci", 3), self.a_step("git-init", 1, "done"), self.a_step("skeleton:python", 2)]
        return SetupState.model_validate(
            {"config-hash": "sha256:" + "a" * 64, "engine-version": "0.1.0", "steps": steps}
        )

    def test_the_location_is_setup_json_in_the_hscaffold_folder(self, tmp_path: Path) -> None:
        assert SetupStateFile().location(tmp_path) == tmp_path / ".hscaffold" / "setup.json"

    def test_exists_follows_the_file(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        assert state_file.exists(tmp_path) is False
        state_file.save(self.a_state(), tmp_path)
        assert state_file.exists(tmp_path) is True

    def test_read_gives_none_with_no_file(self, tmp_path: Path) -> None:
        assert SetupStateFile().read(tmp_path) is None

    def test_save_returns_the_path_and_read_round_trips_steps_given_out_of_order(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        state = self.a_state()
        path = state_file.save(state, tmp_path)
        assert path == tmp_path / ".hscaffold" / "setup.json"
        read = state_file.read(tmp_path)
        assert read is not None
        assert read.ordered_steps() == state.ordered_steps()
        assert read.config_hash == state.config_hash
        assert read.engine_version == state.engine_version

    def test_to_json_has_sorted_keys_kebab_keys_and_steps_by_order(self) -> None:
        data = json.loads(SetupStateFile().to_json(self.a_state()))
        assert list(data) == ["config-hash", "engine-version", "steps"]
        assert [step["order"] for step in data["steps"]] == [1, 2, 3]
        assert all(list(step) == sorted(step) for step in data["steps"])

    def test_to_json_holds_no_null_value(self) -> None:
        assert "null" not in SetupStateFile().to_json(self.a_state())

    def test_to_json_ends_with_one_final_line_break(self) -> None:
        text = SetupStateFile().to_json(self.a_state())
        assert text.endswith("}\n")
        assert not text.endswith("\n\n")

    def test_save_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        SetupStateFile().save(self.a_state(), tmp_path)
        assert sorted(path.name for path in (tmp_path / ".hscaffold").iterdir()) == ["setup.json"]

    def test_save_writes_utf_8_text_equal_to_to_json(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        state = self.a_state()
        path = state_file.save(state, tmp_path)
        assert path.read_bytes().decode("utf-8") == state_file.to_json(state)

    def test_the_error_family_ends_a_run_on_the_failure_code(self) -> None:
        assert SESetupStateFileUnparsable.EXIT_CODE is ExitCode.FAILURE
        assert issubclass(SESetupStateFileUnparsable, SESetupStateFileError)

    def test_a_file_that_is_not_json_is_refused_with_its_line(self, tmp_path: Path) -> None:
        path = tmp_path / ".hscaffold" / "setup.json"
        path.parent.mkdir()
        path.write_text('{\n  "config-hash": ,\n}\n', encoding="utf-8")
        with pytest.raises(SESetupStateFileUnparsable) as raised:
            SetupStateFile().read(tmp_path)
        assert str(path) in raised.value.cause
        assert "line 2" in raised.value.cause

    def test_valid_json_with_a_bad_field_is_refused_with_its_path(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        path = state_file.save(self.a_state(), tmp_path)
        data = json.loads(path.read_text(encoding="utf-8"))
        data["config-hash"] = "md5:x"
        path.write_text(json.dumps(data), encoding="utf-8")
        with pytest.raises(SESetupStateFileInvalid) as raised:
            state_file.read(tmp_path)
        assert raised.value.cause.startswith(str(path))
        assert "config-hash" in raised.value.cause

    def test_a_bad_step_is_refused_as_invalid(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        path = state_file.save(self.a_state(), tmp_path)
        data = json.loads(path.read_text(encoding="utf-8"))
        data["steps"][0]["id"] = "unknown:x"
        path.write_text(json.dumps(data), encoding="utf-8")
        with pytest.raises(SESetupStateFileInvalid) as raised:
            state_file.read(tmp_path)
        assert raised.value.cause.startswith(str(path))

    def test_a_file_that_is_not_utf_8_is_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / ".hscaffold" / "setup.json"
        path.parent.mkdir()
        path.write_bytes(b'{"config-hash": "\xff\xfe"}')
        with pytest.raises(SESetupStateFileUnreadable) as raised:
            SetupStateFile().read(tmp_path)
        assert str(path) in raised.value.cause

    def test_a_folder_in_place_of_the_file_is_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / ".hscaffold" / "setup.json"
        path.mkdir(parents=True)
        with pytest.raises(SESetupStateFileUnreadable):
            SetupStateFile().parse(path)

    def test_a_file_in_place_of_the_hscaffold_folder_cannot_be_saved(self, tmp_path: Path) -> None:
        (tmp_path / ".hscaffold").write_text("not a folder", encoding="utf-8")
        with pytest.raises(SESetupStateFileUnwritable):
            SetupStateFile().save(self.a_state(), tmp_path)

    def test_remove_deletes_the_file_and_a_leftover_and_returns_true(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        path = state_file.save(self.a_state(), tmp_path)
        leftover = path.with_name("setup.json.hscaffold-tmp")
        leftover.write_text("partial", encoding="utf-8")
        assert state_file.remove(tmp_path) is True
        assert not path.exists()
        assert not leftover.exists()

    def test_remove_deletes_the_hscaffold_folder_when_it_is_then_empty(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        state_file.save(self.a_state(), tmp_path)
        state_file.remove(tmp_path)
        assert not (tmp_path / ".hscaffold").exists()

    def test_remove_keeps_the_hscaffold_folder_and_its_other_files(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        state_file.save(self.a_state(), tmp_path)
        manifest = tmp_path / ".hscaffold" / "manifest.json"
        manifest.write_text("{}", encoding="utf-8")
        assert state_file.remove(tmp_path) is True
        assert manifest.read_text(encoding="utf-8") == "{}"

    def test_remove_returns_false_with_no_file(self, tmp_path: Path) -> None:
        assert SetupStateFile().remove(tmp_path) is False

    def test_removing_twice_does_nothing_the_second_time(self, tmp_path: Path) -> None:
        state_file = SetupStateFile()
        state_file.save(self.a_state(), tmp_path)
        assert state_file.remove(tmp_path) is True
        assert state_file.remove(tmp_path) is False
