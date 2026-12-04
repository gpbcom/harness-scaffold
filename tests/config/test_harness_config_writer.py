from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from hscaffold.config.exceptions import SEHarnessFileUnwritable
from hscaffold.config.harness_config_writer import HarnessConfigWriter
from hscaffold.models.config.harness_config.exceptions import SEHarnessConfigCredential
from tests.config.sample_section import SampleSection
from tests.config.token_section import TokenSection


class TestHarnessConfigWriter:
    SECRET: ClassVar[str] = "s3cr3t-value"

    @staticmethod
    def a_sample() -> SampleSection:
        return SampleSection(
            title="Hello",
            tags=["b", "a"],
            enabled=False,
            nested={"zeta": "1", "beta": "2"},
            alpha="x",
        )

    @staticmethod
    def a_token() -> TokenSection:
        return TokenSection.model_construct(token=TestHarnessConfigWriter.SECRET)

    def test_dump_keeps_the_field_order_in_block_style(self) -> None:
        text = HarnessConfigWriter().dump(self.a_sample())
        assert text == "title: Hello\ntags:\n- b\n- a\nenabled: false\nnested:\n  zeta: '1'\n  beta: '2'\nalpha: x\n"

    def test_dump_ends_with_one_line_end(self) -> None:
        text = HarnessConfigWriter().dump(self.a_sample())
        assert text.endswith("\n")
        assert not text.endswith("\n\n")

    def test_dump_leaves_none_fields_out(self) -> None:
        text = HarnessConfigWriter().dump(self.a_sample())
        assert "description" not in text
        assert "token-key" not in text

    def test_dump_writes_non_ascii_characters_as_they_are(self) -> None:
        text = HarnessConfigWriter().dump(SampleSection(description="Grüße"))
        assert "description: Grüße\n" in text
        assert "\\x" not in text

    def test_dump_writes_a_token_key_value(self) -> None:
        text = HarnessConfigWriter().dump(SampleSection.model_validate({"token-key": "my-secret-entry"}))
        assert "token-key: my-secret-entry\n" in text

    def test_write_gives_utf_8_bytes_with_line_feeds_only(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        HarnessConfigWriter().write(SampleSection(description="Grüße"), path)
        data = path.read_bytes()
        assert b"\r" not in data
        assert "Grüße".encode() in data
        assert data.endswith(b"\n")

    def test_writing_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        writer = HarnessConfigWriter()
        writer.write(self.a_sample(), path)
        first = path.read_bytes()
        writer.write(self.a_sample(), path)
        assert path.read_bytes() == first

    def test_dump_refuses_a_credential(self) -> None:
        with pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigWriter().dump(self.a_token())
        assert "token" in raised.value.cause
        assert self.SECRET not in str(raised.value)

    def test_write_refuses_a_credential_and_creates_no_file(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        with pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigWriter().write(self.a_token(), path)
        assert "token" in raised.value.cause
        assert self.SECRET not in str(raised.value)
        assert not path.exists()

    def test_write_refusing_a_credential_leaves_an_existing_file_unchanged(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_bytes(b"before: 1\n")
        with pytest.raises(SEHarnessConfigCredential):
            HarnessConfigWriter().write(self.a_token(), path)
        assert path.read_bytes() == b"before: 1\n"

    def test_a_refused_credential_value_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHarnessConfigCredential):
            HarnessConfigWriter().write(self.a_token(), tmp_path / "harness.yaml")
        assert self.SECRET not in caplog.text

    def test_a_missing_parent_folder_is_unwritable(self, tmp_path: Path) -> None:
        path = tmp_path / "missing" / "harness.yaml"
        with pytest.raises(SEHarnessFileUnwritable) as raised:
            HarnessConfigWriter().write(self.a_sample(), path)
        assert str(path) in raised.value.cause
        assert isinstance(raised.value.__cause__, OSError)
