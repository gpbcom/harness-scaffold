from __future__ import annotations

# Standard library imports
import hashlib
from pathlib import Path
from typing import Tuple

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.module.lifecycle.override.exception import SEProposePathError, SEProposeUnreadableError
from hscaffold.module.lifecycle.override.source.source import OverrideSource


def a_file(path: Path, content: bytes = b"Be brief.\n") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def a_source(tmp_path: Path, overrides_dir: str) -> OverrideSource:
    settings = PersonalSettingsFile(home=tmp_path / "home", environment={}, platform="linux")
    a_file(settings.path(), yaml.safe_dump({"method": {"overrides-dir": overrides_dir}}).encode("utf-8"))
    project = tmp_path / "project"
    project.mkdir(exist_ok=True)
    return OverrideSource(project, settings=settings)


def the_folders(tmp_path: Path) -> Tuple[Path, Path]:
    return tmp_path / "home" / "method", tmp_path / "project" / ".hscaffold" / "overrides"


class TestOverrideSource:
    @pytest.fixture
    def source(self, tmp_path: Path) -> OverrideSource:
        return a_source(tmp_path, str(tmp_path / "home" / "method"))

    def test_a_file_of_the_personal_folder_is_a_personal_variant(self, source: OverrideSource, tmp_path: Path) -> None:
        personal, _ = the_folders(tmp_path)
        path = a_file(personal / "agents" / "implementer.md")

        assert source.kind_of(path) == ShapingInputKind.PERSONAL_VARIANT

    def test_a_file_of_the_project_overrides_is_an_override(self, source: OverrideSource, tmp_path: Path) -> None:
        _, project = the_folders(tmp_path)
        path = a_file(project / "agent" / "implementer.md")

        assert source.kind_of(path) == ShapingInputKind.OVERRIDE

    def test_a_personal_folder_under_the_home_mark_is_expanded(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        source = a_source(tmp_path, "~/method")
        path = a_file(tmp_path / "home" / "method" / "agents" / "reviewer.md")

        assert source.kind_of(path) == ShapingInputKind.PERSONAL_VARIANT
        assert source.relative(path) == "agents/reviewer.md"

    @pytest.mark.parametrize("name", ["elsewhere/agents/implementer.md", "project/src/app.py", "home/notes.md"])
    def test_a_file_elsewhere_has_no_kind(self, source: OverrideSource, tmp_path: Path, name: str) -> None:
        path = a_file(tmp_path / name)

        with pytest.raises(SEProposePathError):
            source.kind_of(path)

    def test_a_personal_file_is_relative_to_the_personal_folder(self, source: OverrideSource, tmp_path: Path) -> None:
        personal, _ = the_folders(tmp_path)

        assert source.relative(a_file(personal / "agents" / "implementer.md")) == "agents/implementer.md"

    def test_a_project_override_is_relative_to_the_overrides_folder(
        self, source: OverrideSource, tmp_path: Path
    ) -> None:
        _, project = the_folders(tmp_path)

        assert source.relative(a_file(project / "skill" / "review" / "SKILL.md")) == "skill/review/SKILL.md"

    def test_a_file_elsewhere_has_no_relative_path(self, source: OverrideSource, tmp_path: Path) -> None:
        with pytest.raises(SEProposePathError):
            source.relative(a_file(tmp_path / "elsewhere" / "file.md"))

    def test_the_content_of_an_override_is_read_as_bytes(self, source: OverrideSource, tmp_path: Path) -> None:
        _, project = the_folders(tmp_path)
        path = a_file(project / "docs" / "a.md", b"one\r\ntwo \xc3\xa9\n")

        assert source.read(path) == b"one\r\ntwo \xc3\xa9\n"

    def test_a_missing_file_is_unreadable(self, source: OverrideSource, tmp_path: Path) -> None:
        _, project = the_folders(tmp_path)

        with pytest.raises(SEProposeUnreadableError):
            source.read(project / "missing.md")

    def test_a_folder_is_unreadable(self, source: OverrideSource, tmp_path: Path) -> None:
        _, project = the_folders(tmp_path)
        folder = project / "docs"
        folder.mkdir(parents=True)

        with pytest.raises(SEProposeUnreadableError):
            source.read(folder)

    def test_a_symbolic_link_is_unreadable(self, source: OverrideSource, tmp_path: Path) -> None:
        _, project = the_folders(tmp_path)
        link = project / "link.md"
        link.parent.mkdir(parents=True)
        link.symlink_to(a_file(tmp_path / "elsewhere.md"))

        with pytest.raises(SEProposeUnreadableError):
            source.read(link)

    @pytest.mark.parametrize("content", [b"", b"Be brief.\n", b"\x00\xff\r\n"])
    def test_the_hash_is_the_sha256_of_the_bytes_as_the_step_records_hold_it(
        self, source: OverrideSource, content: bytes
    ) -> None:
        assert source.hash_of(content) == "sha256:" + hashlib.sha256(content).hexdigest()

    @pytest.mark.parametrize(
        ("relative", "kind", "level", "expected"),
        [
            (
                "agents/implementer.md",
                ShapingInputKind.PERSONAL_VARIANT,
                OverrideLevel.PROJECT,
                ".hscaffold/overrides/agent/implementer.md",
            ),
            (
                "agents/doc-writer.md",
                ShapingInputKind.PERSONAL_VARIANT,
                OverrideLevel.PROJECT,
                ".hscaffold/overrides/agent/doc-writer.md",
            ),
            (
                "docs/guide.md",
                ShapingInputKind.OVERRIDE,
                OverrideLevel.COMPANY,
                "overrides/docs/guide.md",
            ),
            (
                "agent/implementer.md",
                ShapingInputKind.OVERRIDE,
                OverrideLevel.ENGINE,
                "agent/implementer.md",
            ),
        ],
    )
    def test_the_path_at_the_target_level(
        self, source: OverrideSource, relative: str, kind: ShapingInputKind, level: OverrideLevel, expected: str
    ) -> None:
        assert source.target_path(relative, kind, level) == expected

    @pytest.mark.parametrize(
        ("relative", "kind", "level"),
        [
            ("rules.yaml", ShapingInputKind.PERSONAL_VARIANT, OverrideLevel.PROJECT),
            ("packs/agents/implementer.md", ShapingInputKind.PERSONAL_VARIANT, OverrideLevel.PROJECT),
            ("agents/nobody.md", ShapingInputKind.PERSONAL_VARIANT, OverrideLevel.PROJECT),
            ("agents/implementer.txt", ShapingInputKind.PERSONAL_VARIANT, OverrideLevel.PROJECT),
            ("agents/implementer.md", ShapingInputKind.PERSONAL_VARIANT, OverrideLevel.COMPANY),
            ("agents/implementer.md", ShapingInputKind.PERSONAL_VARIANT, OverrideLevel.ENGINE),
            ("docs/guide.md", ShapingInputKind.OVERRIDE, OverrideLevel.PROJECT),
        ],
    )
    def test_a_path_not_valid_at_the_level_is_refused_with_the_path_and_the_level(
        self, source: OverrideSource, relative: str, kind: ShapingInputKind, level: OverrideLevel
    ) -> None:
        with pytest.raises(SEProposePathError) as refused:
            source.target_path(relative, kind, level)

        assert relative in refused.value.message
        assert level.value in refused.value.message
