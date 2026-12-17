from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, Dict, Optional, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.exception import (
    SEHarnessFileKeyInvalid,
    SEHarnessFileMissing,
    SEHarnessFileUnparsable,
    SEHarnessFileUnreadable,
    SEHarnessFileUnwritable,
)
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.git.exception import SEGitConfigInvalidHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidLanguages,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigUnknownKey,
)
from tests.core.config.sample_section import SampleSection
from tests.core.config.token_section import TokenSection


class TestHarnessConfigFile:
    SECRET: ClassVar[str] = "s3cr3t-value"
    CANONICAL: ClassVar[str] = (
        "project:\n"
        "  name: acme-api\n"
        "  description: Billing API for Acme\n"
        "languages:\n"
        "- python\n"
        "- typescript\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: jira\n"
        "  site: https://acme.atlassian.net\n"
        "  project: PRJ\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
        "modules:\n"
        "  tickets: true\n"
        "  specs: true\n"
        "  board: true\n"
        "  rules: true\n"
        "  qa: false\n"
    )

    @staticmethod
    def a_file(path: Path, text: str) -> Path:
        path.write_bytes(text.encode("utf-8"))
        return path

    @staticmethod
    def a_snapshot(folder: Path) -> Dict[str, bytes]:
        return {
            str(item.relative_to(folder)): item.read_bytes() for item in sorted(folder.rglob("*")) if item.is_file()
        }

    def test_the_canonical_file_loads_and_is_written_back_with_the_same_bytes(self, tmp_path: Path) -> None:
        source = self.a_file(tmp_path / "harness.yaml", self.CANONICAL)
        config = HarnessConfigFile().load(source)
        target = tmp_path / "copy.yaml"
        HarnessConfigFile().write(config, target)
        assert target.read_bytes() == self.CANONICAL.encode("utf-8")

    def test_the_canonical_file_with_windows_line_ends_loads(self, tmp_path: Path) -> None:
        crlf = self.a_file(tmp_path / "crlf.yaml", self.CANONICAL.replace("\n", "\r\n"))
        lf = self.a_file(tmp_path / "lf.yaml", self.CANONICAL)
        assert HarnessConfigFile().load(crlf) == HarnessConfigFile().load(lf)

    def test_an_unknown_git_host_is_refused_with_the_path_the_field_and_the_value(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", self.CANONICAL.replace("host: github", "host: svn"))
        with pytest.raises(SEGitConfigInvalidHost) as raised:
            HarnessConfigFile().load(path)
        assert str(path) in raised.value.cause
        assert "git.host" in raised.value.cause
        assert "'svn'" in raised.value.cause
        for host in ("github", "gitlab", "bitbucket", "plain"):
            assert host in raised.value.action

    def test_an_unknown_top_level_key_is_refused_with_the_keys_allowed(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", self.CANONICAL + "colour: blue\n")
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            HarnessConfigFile().load(path)
        assert "colour" in raised.value.cause
        for key in ("project", "languages", "git", "project-management", "ai-tools", "modules"):
            assert key in raised.value.action

    def test_an_unknown_key_inside_git_is_refused_with_the_keys_allowed(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", self.CANONICAL.replace("git:\n", "git:\n  remote: origin\n"))
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            HarnessConfigFile().load(path)
        assert "remote" in raised.value.cause
        assert "host, main-branch, development-branch" in raised.value.action

    def test_languages_that_is_not_a_list_is_refused_with_the_list_expected(self, tmp_path: Path) -> None:
        text = self.CANONICAL.replace("languages:\n- python\n- typescript\n", "languages: python\n")
        path = self.a_file(tmp_path / "harness.yaml", text)
        with pytest.raises(SEHarnessConfigInvalidLanguages) as raised:
            HarnessConfigFile().load(path)
        assert "languages" in raised.value.cause
        assert "list" in raised.value.action

    def test_a_credential_is_refused_and_its_value_is_never_shown_or_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        text = self.CANONICAL.replace("  project: PRJ\n", "  project: PRJ\n  token: s3cr3t-value\n")
        path = self.a_file(tmp_path / "harness.yaml", text)
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigFile().load(path)
        assert "s3cr3t-value" not in str(raised.value)
        assert "s3cr3t-value" not in caplog.text

    def test_a_missing_file_is_refused_with_its_path(self, tmp_path: Path) -> None:
        path = tmp_path / "absent.yaml"
        with pytest.raises(SEHarnessFileMissing) as raised:
            HarnessConfigFile().load(path)
        assert str(path) in raised.value.cause

    def test_a_folder_is_refused_as_unreadable_with_its_path(self, tmp_path: Path) -> None:
        folder = tmp_path / "harness.yaml"
        folder.mkdir()
        with pytest.raises(SEHarnessFileUnreadable) as raised:
            HarnessConfigFile().load(folder)
        assert str(folder) in raised.value.cause

    def test_bytes_that_are_not_utf_8_are_refused_as_unreadable_with_the_path(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_bytes(b"project:\n  name: \xff\xfe\n")
        with pytest.raises(SEHarnessFileUnreadable) as raised:
            HarnessConfigFile().load(path)
        assert str(path) in raised.value.cause

    def test_yaml_that_does_not_parse_is_refused_with_the_path(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "project: [unclosed\n  name: x\n")
        with pytest.raises(SEHarnessFileUnparsable) as raised:
            HarnessConfigFile().load(path)
        assert str(path) in raised.value.cause

    def test_an_empty_file_is_refused_as_an_invalid_section(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "")
        with pytest.raises(SEHarnessConfigInvalidSection):
            HarnessConfigFile().load(path)

    @pytest.mark.parametrize(
        ("text", "error"),
        [
            (CANONICAL, None),
            (CANONICAL.replace("host: github", "host: svn"), SEGitConfigInvalidHost),
            (CANONICAL + "colour: blue\n", SEHarnessConfigUnknownKey),
        ],
    )
    def test_a_load_writes_nothing_after_success_or_refusal(
        self, tmp_path: Path, text: str, error: Optional[Type[Exception]]
    ) -> None:
        folder = tmp_path / "work"
        folder.mkdir()
        path = self.a_file(folder / "harness.yaml", text)
        before = self.a_snapshot(folder)
        if error is None:
            HarnessConfigFile().load(path)
        else:
            with pytest.raises(error):
                HarnessConfigFile().load(path)
        assert self.a_snapshot(folder) == before

    def test_validate_returns_a_config_equal_to_the_loaded_one(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", self.CANONICAL)
        data = yaml.safe_load(self.CANONICAL)
        harness_file = HarnessConfigFile()
        validated = harness_file.validate(data)
        assert isinstance(validated, HarnessConfig)
        assert validated == harness_file.load(path)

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
        return TokenSection.model_construct(token=TestHarnessConfigFile.SECRET)

    def test_dump_keeps_the_field_order_in_block_style(self) -> None:
        text = HarnessConfigFile().dump(self.a_sample())
        assert text == "title: Hello\ntags:\n- b\n- a\nenabled: false\nnested:\n  zeta: '1'\n  beta: '2'\nalpha: x\n"

    def test_dump_ends_with_one_line_end(self) -> None:
        text = HarnessConfigFile().dump(self.a_sample())
        assert text.endswith("\n")
        assert not text.endswith("\n\n")

    def test_dump_leaves_none_fields_out(self) -> None:
        text = HarnessConfigFile().dump(self.a_sample())
        assert "description" not in text
        assert "token-key" not in text

    def test_dump_writes_non_ascii_characters_as_they_are(self) -> None:
        text = HarnessConfigFile().dump(SampleSection(description="Grüße"))
        assert "description: Grüße\n" in text
        assert "\\x" not in text

    def test_dump_writes_a_token_key_value(self) -> None:
        text = HarnessConfigFile().dump(SampleSection.model_validate({"token-key": "my-secret-entry"}))
        assert "token-key: my-secret-entry\n" in text

    def test_write_gives_utf_8_bytes_with_line_feeds_only(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        HarnessConfigFile().write(SampleSection(description="Grüße"), path)
        data = path.read_bytes()
        assert b"\r" not in data
        assert "Grüße".encode() in data
        assert data.endswith(b"\n")

    def test_writing_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        harness_file = HarnessConfigFile()
        harness_file.write(self.a_sample(), path)
        first = path.read_bytes()
        harness_file.write(self.a_sample(), path)
        assert path.read_bytes() == first

    def test_dump_refuses_a_credential(self) -> None:
        with pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigFile().dump(self.a_token())
        assert "token" in raised.value.cause
        assert self.SECRET not in str(raised.value)

    def test_write_refuses_a_credential_and_creates_no_file(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        with pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigFile().write(self.a_token(), path)
        assert "token" in raised.value.cause
        assert self.SECRET not in str(raised.value)
        assert not path.exists()

    def test_write_refusing_a_credential_leaves_an_existing_file_unchanged(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_bytes(b"before: 1\n")
        with pytest.raises(SEHarnessConfigCredential):
            HarnessConfigFile().write(self.a_token(), path)
        assert path.read_bytes() == b"before: 1\n"

    def test_a_refused_credential_value_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHarnessConfigCredential):
            HarnessConfigFile().write(self.a_token(), tmp_path / "harness.yaml")
        assert self.SECRET not in caplog.text

    def test_a_missing_parent_folder_is_unwritable(self, tmp_path: Path) -> None:
        path = tmp_path / "missing" / "harness.yaml"
        with pytest.raises(SEHarnessFileUnwritable) as raised:
            HarnessConfigFile().write(self.a_sample(), path)
        assert str(path) in raised.value.cause
        assert raised.value.cause.startswith(f"Cannot write {path}: ")
        assert isinstance(raised.value.__cause__, OSError)

    def test_read_data_returns_a_partial_file_without_validating_it(self, tmp_path: Path) -> None:
        source = self.a_file(tmp_path / "harness.yaml", "git:\n  host: gitlab\n")
        assert HarnessConfigFile().read_data(source) == {"git": {"host": "gitlab"}}

    def test_read_data_gives_none_for_an_empty_file(self, tmp_path: Path) -> None:
        source = self.a_file(tmp_path / "harness.yaml", "")
        assert HarnessConfigFile().read_data(source) is None

    def test_read_data_refuses_a_missing_path(self, tmp_path: Path) -> None:
        with pytest.raises(SEHarnessFileMissing):
            HarnessConfigFile().read_data(tmp_path / "absent.yaml")

    def test_read_data_refuses_a_folder(self, tmp_path: Path) -> None:
        with pytest.raises(SEHarnessFileUnreadable):
            HarnessConfigFile().read_data(tmp_path)

    def test_read_data_refuses_bytes_that_are_not_utf_8(self, tmp_path: Path) -> None:
        source = tmp_path / "harness.yaml"
        source.write_bytes(b"git: \xff\xfe\n")
        with pytest.raises(SEHarnessFileUnreadable):
            HarnessConfigFile().read_data(source)

    def test_read_data_refuses_invalid_yaml(self, tmp_path: Path) -> None:
        source = self.a_file(tmp_path / "harness.yaml", "git: [unclosed\n")
        with pytest.raises(SEHarnessFileUnparsable):
            HarnessConfigFile().read_data(source)

    def test_read_data_does_not_change_the_file(self, tmp_path: Path) -> None:
        source = self.a_file(tmp_path / "harness.yaml", "git:\n  host: gitlab\n")
        before = self.a_snapshot(tmp_path)
        HarnessConfigFile().read_data(source)
        assert self.a_snapshot(tmp_path) == before

    def test_a_write_leaves_only_harness_yaml_with_the_dumped_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        harness_file = HarnessConfigFile()
        harness_file.write(self.a_sample(), path)
        assert sorted(item.name for item in tmp_path.iterdir()) == ["harness.yaml"]
        assert path.read_bytes() == harness_file.dump(self.a_sample()).encode("utf-8")
        assert b"\r" not in path.read_bytes()

    def test_a_write_over_an_existing_file_replaces_it_whole(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_bytes(b"before: " + b"x" * 5000 + b"\n")
        HarnessConfigFile().write(self.a_sample(), path)
        assert path.read_bytes() == HarnessConfigFile().dump(self.a_sample()).encode("utf-8")
        assert sorted(item.name for item in tmp_path.iterdir()) == ["harness.yaml"]

    def test_a_folder_as_the_target_is_unwritable_and_left_as_it_was(self, tmp_path: Path) -> None:
        folder = tmp_path / "harness.yaml"
        folder.mkdir()
        (folder / "keep.txt").write_bytes(b"kept")
        before = self.a_snapshot(tmp_path)
        with pytest.raises(SEHarnessFileUnwritable) as raised:
            HarnessConfigFile().write(self.a_sample(), folder)
        assert str(folder) in raised.value.cause
        assert isinstance(raised.value.__cause__, OSError)
        assert folder.is_dir()
        assert self.a_snapshot(tmp_path) == before
        assert sorted(item.name for item in tmp_path.iterdir()) == ["harness.yaml"]

    def test_a_missing_parent_folder_is_unwritable_with_its_action(self, tmp_path: Path) -> None:
        with pytest.raises(SEHarnessFileUnwritable) as raised:
            HarnessConfigFile().write(self.a_sample(), tmp_path / "missing" / "harness.yaml")
        assert raised.value.action == "Check that the folder exists and that you may write to it."
        assert not (tmp_path / "missing").exists()

    def test_a_credential_writes_nothing_at_all(self, tmp_path: Path) -> None:
        with pytest.raises(SEHarnessConfigCredential):
            HarnessConfigFile().write(self.a_token(), tmp_path / "harness.yaml")
        assert list(tmp_path.iterdir()) == []

    def test_an_unwritable_error_is_not_a_success_exit_code(self) -> None:
        assert SEHarnessFileUnwritable.EXIT_CODE != ExitCode.SUCCESS

    def test_a_language_with_a_toolchain_loads_and_is_dumped_back_as_written(self, tmp_path: Path) -> None:
        text = self.CANONICAL.replace(
            "languages:\n- python\n- typescript\n",
            "languages:\n- python\n- id: typescript\n  toolchain: npm\n",
        )
        path = self.a_file(tmp_path / "harness.yaml", text)
        harness_file = HarnessConfigFile()
        assert harness_file.dump(harness_file.load(path)) == text

    def test_write_keys_creates_a_missing_file_with_only_the_keys_given(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        written = HarnessConfigFile().write_keys({"git.host": "gitlab", "languages": ["python"]}, path)
        assert written is True
        assert yaml.safe_load(path.read_text(encoding="utf-8")) == {"git": {"host": "gitlab"}, "languages": ["python"]}

    def test_write_keys_keeps_the_other_keys_of_an_existing_file_and_their_order(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "project:\n  name: acme\nmodules:\n  qa: false\n")
        HarnessConfigFile().write_keys({"languages": ["python"]}, path)
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert list(data) == ["project", "modules", "languages"]
        assert data["project"] == {"name": "acme"}
        assert data["modules"] == {"qa": False}

    def test_write_keys_appends_new_top_level_keys_in_the_order_given(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        HarnessConfigFile().write_keys({"languages": ["python"], "git.host": "github"}, path)
        assert list(yaml.safe_load(path.read_text(encoding="utf-8"))) == ["languages", "git"]

    def test_write_keys_merges_a_dotted_key_into_an_existing_mapping(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "git:\n  host: github\n  main-branch: main\n")
        HarnessConfigFile().write_keys({"git.host": "gitlab"}, path)
        assert yaml.safe_load(path.read_text(encoding="utf-8")) == {"git": {"host": "gitlab", "main-branch": "main"}}

    def test_write_keys_a_second_call_with_the_same_values_writes_nothing(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        harness_file = HarnessConfigFile()
        values: Dict[str, JsonValue] = {"git.host": "gitlab", "languages": ["python"]}
        assert harness_file.write_keys(values, path) is True
        first = path.read_bytes()
        assert harness_file.write_keys(values, path) is False
        assert path.read_bytes() == first

    def test_write_keys_an_invalid_value_is_refused_with_the_key_and_the_value_and_writes_nothing(
        self, tmp_path: Path
    ) -> None:
        folder = tmp_path / "work"
        folder.mkdir()
        path = self.a_file(folder / "harness.yaml", "project:\n  name: acme\n")
        before = self.a_snapshot(folder)
        with pytest.raises(SEHarnessFileKeyInvalid) as raised:
            HarnessConfigFile().write_keys({"git.host": "nowhere"}, path)
        assert "git.host" in raised.value.cause
        assert "'nowhere'" in raised.value.cause
        assert self.a_snapshot(folder) == before

    def test_write_keys_an_invalid_value_creates_no_file(self, tmp_path: Path) -> None:
        with pytest.raises(SEHarnessFileKeyInvalid):
            HarnessConfigFile().write_keys({"git.host": "nowhere"}, tmp_path / "harness.yaml")
        assert list(tmp_path.iterdir()) == []

    def test_a_key_invalid_error_exits_with_the_usage_code(self) -> None:
        assert SEHarnessFileKeyInvalid.EXIT_CODE == ExitCode.USAGE

    def test_write_keys_refuses_a_top_level_key_that_harness_config_does_not_have(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        with pytest.raises(SEHarnessFileKeyInvalid) as raised:
            HarnessConfigFile().write_keys({"gui": "yes"}, path)
        assert "gui" in raised.value.cause
        assert not path.exists()

    def test_write_keys_refuses_a_credential_key_and_writes_nothing(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "project:\n  name: acme\n")
        before = path.read_bytes()
        with pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigFile().write_keys({"project-management.token": self.SECRET}, path)
        assert self.SECRET not in str(raised.value)
        assert path.read_bytes() == before

    def test_write_keys_refuses_a_file_that_is_not_a_mapping(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "- a\n- b\n")
        with pytest.raises(SEHarnessFileKeyInvalid):
            HarnessConfigFile().write_keys({"languages": ["python"]}, path)
        assert path.read_bytes() == b"- a\n- b\n"

    def test_write_keys_refuses_a_path_through_a_value_that_is_not_a_mapping(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "git: github\n")
        with pytest.raises(SEHarnessFileKeyInvalid):
            HarnessConfigFile().write_keys({"git.host": "gitlab"}, path)
        assert path.read_bytes() == b"git: github\n"

    def test_write_keys_fills_an_empty_file(self, tmp_path: Path) -> None:
        path = self.a_file(tmp_path / "harness.yaml", "")
        assert HarnessConfigFile().write_keys({"git.host": "gitlab"}, path) is True
        assert yaml.safe_load(path.read_text(encoding="utf-8")) == {"git": {"host": "gitlab"}}

    def test_write_keys_gives_utf_8_bytes_with_line_feeds_only(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        HarnessConfigFile().write_keys({"project.description": "Grüße"}, path)
        data = path.read_bytes()
        assert b"\r" not in data
        assert "Grüße".encode() in data
        assert data.endswith(b"\n")
