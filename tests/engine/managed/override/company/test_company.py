from __future__ import annotations

# Standard library imports
import hashlib
import json
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.company.company import CompanyOverrideFolder
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.engine.managed.override.target.target import OverrideTarget
from tests.engine.managed.override.override.helpers import (
    EXTEND_HEADER,
    OVERRIDES_FOLDER,
    TARGET,
    snapshot,
    write_override,
)


class TestCompanyOverrideFolder:
    COMPANY: ClassVar[str] = ".hscaffold/company/overrides"
    COMPANY_EXTEND: ClassVar[bytes] = f"{EXTEND_HEADER}\ncompany line\n".encode()
    PROJECT_EXTEND: ClassVar[bytes] = f"{EXTEND_HEADER}\nproject line\n".encode()

    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    def layered(self, targets: List[OverrideTarget]) -> Dict[str, List[OverrideLayer]]:
        return {target.path: target.layers for target in targets}

    def company_write(self, root: Path, target: str, data: bytes) -> Path:
        return write_override(root, target, data, folder=self.COMPANY)

    def merge(self, root: Path, target: str = TARGET, rendered: str = "plain\n") -> OverrideReport:
        return CompanyOverrideFolder(root, self.COMPANY).merge_all({target: rendered})

    def layers_of(self, report: OverrideReport, target: str = TARGET) -> List[Tuple[str, str]]:
        return [(layer.path, layer.hash) for layer in self.layered(report.layers)[target]]

    def layer(self, folder: str, data: bytes, target: str = TARGET) -> Tuple[str, str]:
        return f"{folder}/{target}", "sha256:" + hashlib.sha256(data).hexdigest()

    def test_it_is_an_override_folder_with_a_second_one_for_the_company(self, tmp_path: Path) -> None:
        folder = CompanyOverrideFolder(tmp_path, self.COMPANY)
        assert isinstance(folder, OverrideFolder)
        assert isinstance(folder.company, OverrideFolder)
        assert folder.path == tmp_path / OverrideFolder.DEFAULT_FOLDER
        assert folder.company.path == tmp_path / self.COMPANY

    def test_the_project_folder_can_be_chosen(self, tmp_path: Path) -> None:
        self.company_write(tmp_path, TARGET, self.COMPANY_EXTEND)
        write_override(tmp_path, TARGET, self.PROJECT_EXTEND, folder="mine")
        report = CompanyOverrideFolder(tmp_path, self.COMPANY, folder="mine").merge_all({TARGET: "plain\n"})
        assert self.texts(report.merged) == {TARGET: "plain\ncompany line\nproject line\n"}
        assert self.layers_of(report) == [
            self.layer(self.COMPANY, self.COMPANY_EXTEND),
            self.layer("mine", self.PROJECT_EXTEND),
        ]

    def test_no_override_at_either_level_leaves_the_text_unchanged(self, tmp_path: Path) -> None:
        report = self.merge(tmp_path)
        assert self.texts(report.merged) == {TARGET: "plain\n"}
        assert report.applied == []
        assert self.texts(report.skipped) == {}
        assert self.layered(report.layers) == {}
        assert report.orphans == []

    @pytest.mark.parametrize(
        ("data", "expected"),
        [
            pytest.param(b"company only\n", "company only\n", id="replace"),
            pytest.param(f"{EXTEND_HEADER}\ncompany line\n".encode(), "plain\ncompany line\n", id="extend"),
        ],
    )
    def test_a_company_override_alone_is_applied(self, tmp_path: Path, data: bytes, expected: str) -> None:
        self.company_write(tmp_path, TARGET, data)
        report = self.merge(tmp_path)
        assert self.texts(report.merged) == {TARGET: expected}
        assert report.applied == [TARGET]
        assert self.layers_of(report) == [self.layer(self.COMPANY, data)]

    @pytest.mark.parametrize(
        "company",
        [
            pytest.param(b"company only\n", id="company-replace"),
            pytest.param(f"{EXTEND_HEADER}\ncompany line\n".encode(), id="company-extend"),
        ],
    )
    def test_a_project_replace_wins_whole_and_lists_only_its_own_layer(self, tmp_path: Path, company: bytes) -> None:
        self.company_write(tmp_path, TARGET, company)
        write_override(tmp_path, TARGET, b"project only\n")
        report = self.merge(tmp_path)
        assert self.texts(report.merged) == {TARGET: "project only\n"}
        assert report.applied == [TARGET]
        assert self.layers_of(report) == [self.layer(OVERRIDES_FOLDER, b"project only\n")]

    @pytest.mark.parametrize(
        ("company", "expected"),
        [
            pytest.param(b"company only\n", "company only\nproject line\n", id="company-replace"),
            pytest.param(
                f"{EXTEND_HEADER}\ncompany line\n".encode(), "plain\ncompany line\nproject line\n", id="company-extend"
            ),
        ],
    )
    def test_a_project_extend_is_applied_on_top_of_the_company_result(
        self, tmp_path: Path, company: bytes, expected: str
    ) -> None:
        self.company_write(tmp_path, TARGET, company)
        write_override(tmp_path, TARGET, self.PROJECT_EXTEND)
        report = self.merge(tmp_path)
        assert self.texts(report.merged) == {TARGET: expected}
        assert report.applied == [TARGET]
        assert self.layers_of(report) == [
            self.layer(self.COMPANY, company),
            self.layer(OVERRIDES_FOLDER, self.PROJECT_EXTEND),
        ]

    def test_structured_extends_are_merged_company_first(self, tmp_path: Path) -> None:
        header = "// hscaffold-override: extend"
        styles = {".json": CommentStyle.SLASH}
        self.company_write(tmp_path, "a.json", f'{header}\n{{"list": [2], "who": "company", "c": 1}}'.encode())
        write_override(tmp_path, "a.json", f'{header}\n{{"list": [3], "who": "project"}}'.encode())
        folder = CompanyOverrideFolder(tmp_path, self.COMPANY, comment_styles=styles)
        report = folder.merge_all({"a.json": '{"list": [1]}\n'})
        assert json.loads(self.texts(report.merged)["a.json"]) == {"list": [1, 2, 3], "who": "project", "c": 1}

    def test_a_project_extend_without_a_company_override_is_as_an_override_folder(self, tmp_path: Path) -> None:
        write_override(tmp_path, TARGET, self.PROJECT_EXTEND)
        report = self.merge(tmp_path)
        today = OverrideFolder(tmp_path).merge_all({TARGET: "plain\n"})
        assert self.texts(report.merged) == self.texts(today.merged)
        assert report.applied == today.applied
        assert self.texts(report.skipped) == self.texts(today.skipped)
        assert report.orphans == today.orphans
        assert self.layers_of(report) == [self.layer(OVERRIDES_FOLDER, self.PROJECT_EXTEND)]

    def test_each_target_takes_the_overrides_of_its_own_path(self, tmp_path: Path) -> None:
        self.company_write(tmp_path, "company.md", b"company\n")
        write_override(tmp_path, "project.md", b"project\n")
        folder = CompanyOverrideFolder(tmp_path, self.COMPANY)
        report = folder.merge_all({"project.md": "p\n", "plain.md": "q\n", "company.md": "c\n"})
        assert self.texts(report.merged) == {"company.md": "company\n", "plain.md": "q\n", "project.md": "project\n"}
        assert report.applied == ["company.md", "project.md"]
        assert sorted(self.layered(report.layers)) == ["company.md", "project.md"]

    @pytest.mark.parametrize(
        "invalid_folder",
        [pytest.param(COMPANY, id="company"), pytest.param(OVERRIDES_FOLDER, id="project")],
    )
    @pytest.mark.parametrize(
        ("target", "data"),
        [
            pytest.param("bad.md", b"\xff\xfe bad", id="not-utf-8"),
            pytest.param("bad.json", b"{not json", id="not-json"),
        ],
    )
    def test_an_invalid_override_at_either_level_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, invalid_folder: str, target: str, data: bytes
    ) -> None:
        write_override(tmp_path, target, data, folder=invalid_folder)
        self.company_write(tmp_path, "good.md", b"good\n")
        folder = CompanyOverrideFolder(tmp_path, self.COMPANY)
        with caplog.at_level(logging.WARNING):
            report = folder.merge_all({target: "{}\n", "good.md": "g\n"})
        assert list(self.texts(report.skipped)) == [target]
        assert target in self.texts(report.skipped)[target]
        assert self.texts(report.merged) == {"good.md": "good\n"}
        assert report.applied == ["good.md"]
        assert list(self.layered(report.layers)) == ["good.md"]
        assert any(record.levelno == logging.WARNING and target in record.getMessage() for record in caplog.records)

    def test_an_invalid_project_extend_over_a_company_override_skips_the_target(self, tmp_path: Path) -> None:
        header = "// hscaffold-override: extend"
        self.company_write(tmp_path, "a.json", b'{"c": 1}')
        write_override(tmp_path, "a.json", f"{header}\n{{not json".encode())
        folder = CompanyOverrideFolder(tmp_path, self.COMPANY, comment_styles={".json": CommentStyle.SLASH})
        report = folder.merge_all({"a.json": "{}\n"})
        assert list(self.texts(report.skipped)) == ["a.json"]
        assert self.texts(report.merged) == {}
        assert report.applied == []
        assert self.layered(report.layers) == {}

    def test_a_company_override_of_a_team_owned_file_is_refused(self, tmp_path: Path) -> None:
        self.company_write(tmp_path, TARGET, b"company only\n")
        folder = CompanyOverrideFolder(tmp_path, self.COMPANY, team_owned=[TARGET])
        report = folder.merge_all({TARGET: "plain\n"})
        assert list(self.texts(report.skipped)) == [TARGET]
        assert self.texts(report.merged) == {}

    def test_the_orphans_are_those_of_both_folders_sorted_once(self, tmp_path: Path) -> None:
        self.company_write(tmp_path, "z-company.md", b"z\n")
        self.company_write(tmp_path, "both.md", b"company\n")
        write_override(tmp_path, "both.md", b"project\n")
        write_override(tmp_path, "a-project.md", b"a\n")
        report = self.merge(tmp_path)
        assert report.orphans == ["a-project.md", "both.md", "z-company.md"]
        assert self.texts(report.merged) == {TARGET: "plain\n"}

    @pytest.mark.parametrize("target", ["agent/planner.md", "skill/release/SKILL.md"])
    def test_a_neutral_target_is_kept_as_rendered_and_is_no_orphan(self, tmp_path: Path, target: str) -> None:
        self.company_write(tmp_path, target, b"company only\n")
        write_override(tmp_path, target, b"project only\n")
        report = self.merge(tmp_path, target=target)
        assert self.texts(report.merged) == {target: "plain\n"}
        assert report.applied == []
        assert self.layered(report.layers) == {}
        assert report.orphans == []

    def test_no_override_file_of_either_level_is_touched(self, tmp_path: Path) -> None:
        self.company_write(tmp_path, TARGET, self.COMPANY_EXTEND)
        write_override(tmp_path, TARGET, self.PROJECT_EXTEND)
        before = snapshot(tmp_path), snapshot(tmp_path, folder=self.COMPANY)
        self.merge(tmp_path)
        assert (snapshot(tmp_path), snapshot(tmp_path, folder=self.COMPANY)) == before
