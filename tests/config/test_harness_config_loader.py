from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Dict, Optional, Type

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.config.exceptions import (
    SEHarnessFileMissing,
    SEHarnessFileUnparsable,
    SEHarnessFileUnreadable,
)
from hscaffold.config.harness_config_loader import HarnessConfigLoader
from hscaffold.config.harness_config_writer import HarnessConfigWriter
from hscaffold.models.config.git.exceptions import SEGitConfigInvalidHost
from hscaffold.models.config.harness_config.exceptions import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidLanguages,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigUnknownKey,
)
from hscaffold.models.config.harness_config.harness_config import HarnessConfig

CANONICAL = (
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


def _write(path: Path, text: str) -> Path:
    path.write_bytes(text.encode("utf-8"))
    return path


def _snapshot(folder: Path) -> Dict[str, bytes]:
    return {str(item.relative_to(folder)): item.read_bytes() for item in sorted(folder.rglob("*")) if item.is_file()}


class TestHarnessConfigLoader:
    def test_the_canonical_file_loads_and_is_written_back_with_the_same_bytes(self, tmp_path: Path) -> None:
        source = _write(tmp_path / "harness.yaml", CANONICAL)
        config = HarnessConfigLoader().load(source)
        target = tmp_path / "copy.yaml"
        HarnessConfigWriter().write(config, target)
        assert target.read_bytes() == CANONICAL.encode("utf-8")

    def test_the_canonical_file_with_windows_line_ends_loads(self, tmp_path: Path) -> None:
        crlf = _write(tmp_path / "crlf.yaml", CANONICAL.replace("\n", "\r\n"))
        lf = _write(tmp_path / "lf.yaml", CANONICAL)
        assert HarnessConfigLoader().load(crlf) == HarnessConfigLoader().load(lf)

    def test_an_unknown_git_host_is_refused_with_the_path_the_field_and_the_value(self, tmp_path: Path) -> None:
        path = _write(tmp_path / "harness.yaml", CANONICAL.replace("host: github", "host: svn"))
        with pytest.raises(SEGitConfigInvalidHost) as raised:
            HarnessConfigLoader().load(path)
        assert str(path) in raised.value.cause
        assert "git.host" in raised.value.cause
        assert "'svn'" in raised.value.cause
        for host in ("github", "gitlab", "bitbucket", "plain"):
            assert host in raised.value.action

    def test_an_unknown_top_level_key_is_refused_with_the_keys_allowed(self, tmp_path: Path) -> None:
        path = _write(tmp_path / "harness.yaml", CANONICAL + "colour: blue\n")
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            HarnessConfigLoader().load(path)
        assert "colour" in raised.value.cause
        for key in ("project", "languages", "git", "project-management", "ai-tools", "modules"):
            assert key in raised.value.action

    def test_an_unknown_key_inside_git_is_refused_with_the_keys_allowed(self, tmp_path: Path) -> None:
        path = _write(tmp_path / "harness.yaml", CANONICAL.replace("git:\n", "git:\n  remote: origin\n"))
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            HarnessConfigLoader().load(path)
        assert "remote" in raised.value.cause
        assert "host, main-branch, development-branch" in raised.value.action

    def test_languages_that_is_not_a_list_is_refused_with_the_list_expected(self, tmp_path: Path) -> None:
        text = CANONICAL.replace("languages:\n- python\n- typescript\n", "languages: python\n")
        path = _write(tmp_path / "harness.yaml", text)
        with pytest.raises(SEHarnessConfigInvalidLanguages) as raised:
            HarnessConfigLoader().load(path)
        assert "languages" in raised.value.cause
        assert "list" in raised.value.action

    def test_a_credential_is_refused_and_its_value_is_never_shown_or_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        text = CANONICAL.replace("  project: PRJ\n", "  project: PRJ\n  token: s3cr3t-value\n")
        path = _write(tmp_path / "harness.yaml", text)
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigLoader().load(path)
        assert "s3cr3t-value" not in str(raised.value)
        assert "s3cr3t-value" not in caplog.text

    def test_a_missing_file_is_refused_with_its_path(self, tmp_path: Path) -> None:
        path = tmp_path / "absent.yaml"
        with pytest.raises(SEHarnessFileMissing) as raised:
            HarnessConfigLoader().load(path)
        assert str(path) in raised.value.cause

    def test_a_folder_is_refused_as_unreadable_with_its_path(self, tmp_path: Path) -> None:
        folder = tmp_path / "harness.yaml"
        folder.mkdir()
        with pytest.raises(SEHarnessFileUnreadable) as raised:
            HarnessConfigLoader().load(folder)
        assert str(folder) in raised.value.cause

    def test_bytes_that_are_not_utf_8_are_refused_as_unreadable_with_the_path(self, tmp_path: Path) -> None:
        path = tmp_path / "harness.yaml"
        path.write_bytes(b"project:\n  name: \xff\xfe\n")
        with pytest.raises(SEHarnessFileUnreadable) as raised:
            HarnessConfigLoader().load(path)
        assert str(path) in raised.value.cause

    def test_yaml_that_does_not_parse_is_refused_with_the_path(self, tmp_path: Path) -> None:
        path = _write(tmp_path / "harness.yaml", "project: [unclosed\n  name: x\n")
        with pytest.raises(SEHarnessFileUnparsable) as raised:
            HarnessConfigLoader().load(path)
        assert str(path) in raised.value.cause

    def test_an_empty_file_is_refused_as_an_invalid_section(self, tmp_path: Path) -> None:
        path = _write(tmp_path / "harness.yaml", "")
        with pytest.raises(SEHarnessConfigInvalidSection):
            HarnessConfigLoader().load(path)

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
        path = _write(folder / "harness.yaml", text)
        before = _snapshot(folder)
        if error is None:
            HarnessConfigLoader().load(path)
        else:
            with pytest.raises(error):
                HarnessConfigLoader().load(path)
        assert _snapshot(folder) == before

    def test_validate_returns_a_config_equal_to_the_loaded_one(self, tmp_path: Path) -> None:
        path = _write(tmp_path / "harness.yaml", CANONICAL)
        data = yaml.safe_load(CANONICAL)
        loader = HarnessConfigLoader()
        validated = loader.validate(data)
        assert isinstance(validated, HarnessConfig)
        assert validated == loader.load(path)
