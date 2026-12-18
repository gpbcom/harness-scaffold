from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileKeyInvalid
from hscaffold.core.config.file import HarnessConfigFile


class TestTelemetryKey:
    UNREADABLE_CASES = [
        pytest.param(b"project:\n  name: acme\n", id="key-absent"),
        pytest.param(b"telemetry: false\n", id="false"),
        pytest.param(b'telemetry: "true"\n', id="string-true"),
        pytest.param(b"telemetry: 1\n", id="one"),
        pytest.param(b"", id="empty-file"),
        pytest.param(b"- telemetry\n- true\n", id="list"),
        pytest.param(b"telemetry: \xff\xfe\xfa\n", id="not-utf-8"),
        pytest.param(b"telemetry: [unclosed\n  : {\n", id="invalid-yaml"),
    ]

    def a_file(self, folder: Path, content: bytes) -> Path:
        path = folder / "harness.yaml"
        path.write_bytes(content)
        return path

    @pytest.mark.parametrize("text", ["telemetry: true\n", "telemetry: on\n", "project:\n  name: a\ntelemetry: true\n"])
    def test_a_boolean_true_telemetry_key_gives_true(self, tmp_path: Path, text: str) -> None:
        path = self.a_file(tmp_path, text.encode())
        assert HarnessConfigFile().is_telemetry_on(path) is True

    @pytest.mark.parametrize("content", UNREADABLE_CASES)
    def test_every_other_file_content_gives_false(self, tmp_path: Path, content: bytes) -> None:
        path = self.a_file(tmp_path, content)
        assert HarnessConfigFile().is_telemetry_on(path) is False

    def test_a_missing_file_gives_false(self, tmp_path: Path) -> None:
        assert HarnessConfigFile().is_telemetry_on(tmp_path / "harness.yaml") is False

    def test_a_folder_gives_false(self, tmp_path: Path) -> None:
        assert HarnessConfigFile().is_telemetry_on(tmp_path) is False

    @pytest.mark.parametrize("content", [*UNREADABLE_CASES, pytest.param(b"telemetry: true\n", id="true")])
    def test_reading_the_key_logs_nothing_above_info(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, content: bytes
    ) -> None:
        path = self.a_file(tmp_path, content)
        with caplog.at_level(logging.DEBUG):
            HarnessConfigFile().is_telemetry_on(path)
        assert [record for record in caplog.records if record.levelno > logging.INFO] == []

    @pytest.mark.parametrize("which", ["missing", "folder"])
    def test_a_missing_file_or_a_folder_logs_nothing_above_info(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, which: str
    ) -> None:
        path = tmp_path / "harness.yaml" if which == "missing" else tmp_path
        with caplog.at_level(logging.DEBUG):
            HarnessConfigFile().is_telemetry_on(path)
        assert [record for record in caplog.records if record.levelno > logging.INFO] == []

    @pytest.mark.parametrize("content", [*UNREADABLE_CASES, pytest.param(b"telemetry: true\n", id="true")])
    def test_reading_the_key_never_changes_the_file(self, tmp_path: Path, content: bytes) -> None:
        path = self.a_file(tmp_path, content)
        HarnessConfigFile().is_telemetry_on(path)
        assert path.read_bytes() == content
        assert [item.name for item in tmp_path.iterdir()] == ["harness.yaml"]

    def test_no_value_of_the_file_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        secret = "s3cr3t-value-xyz"
        path = self.a_file(tmp_path, f"project:\n  name: {secret}\ntelemetry: {secret}\n".encode())
        with caplog.at_level(logging.DEBUG):
            HarnessConfigFile().is_telemetry_on(path)
        assert secret not in caplog.text

    def test_write_keys_adds_the_telemetry_key_at_the_end_and_keeps_the_others(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path, b"project:\n  name: acme\nmodules:\n  qa: false\n")
        assert HarnessConfigFile().write_keys({"telemetry": True}, path) is True
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert list(data) == ["project", "modules", "telemetry"]
        assert data["telemetry"] is True
        assert data["project"] == {"name": "acme"}
        assert data["modules"] == {"qa": False}

    def test_write_keys_a_second_call_with_the_telemetry_key_returns_false(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path, b"project:\n  name: acme\n")
        harness_file = HarnessConfigFile()
        assert harness_file.write_keys({"telemetry": True}, path) is True
        first = path.read_bytes()
        assert harness_file.write_keys({"telemetry": True}, path) is False
        assert path.read_bytes() == first

    def test_a_written_telemetry_key_reads_back_as_true(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path, b"project:\n  name: acme\n")
        harness_file = HarnessConfigFile()
        harness_file.write_keys({"telemetry": True}, path)
        assert harness_file.is_telemetry_on(path) is True

    @pytest.mark.parametrize("value", ["yes", "true", 1, ["x"]])
    def test_write_keys_refuses_a_telemetry_value_that_is_not_a_boolean(self, tmp_path: Path, value: JsonValue) -> None:
        content = b"project:\n  name: acme\n"
        path = self.a_file(tmp_path, content)
        with pytest.raises(SEHarnessFileKeyInvalid):
            HarnessConfigFile().write_keys({"telemetry": value}, path)
        assert path.read_bytes() == content
        assert [item.name for item in tmp_path.iterdir()] == ["harness.yaml"]
