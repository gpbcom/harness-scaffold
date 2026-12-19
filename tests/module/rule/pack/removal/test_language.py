from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.module.rule.pack.removal.removal import RulePackRemoval
from tests.module.rule.pack.project import RulePackProject
from tests.module.rule.pack.removal.helpers import REASON, a_removal, packs_of


class TestLanguage:
    ONE = "tests/convention/scanner/shape/one_class_per_file.py"
    TWO = "tests/convention/scanner/shape/files_per_folder.py"

    def project(self, root: Path) -> RulePackProject:
        project = RulePackProject(root)
        entries = [
            {
                "path": path,
                "tool": "claude-code",
                "kind": "rule",
                "template": "pack/python/scanner@0.1.0",
                "hash": "sha256:" + digit * 64,
            }
            for path, digit in ((self.ONE, "a"), (self.TWO, "b"))
        ]
        for path in (self.ONE, self.TWO):
            project.write(path, "x = 1\n")
        manifest = Manifest.model_validate(
            {"manifest-version": 1, "engine-version": "0.1.0", "scope": "project", "root": ".", "files": entries}
        )
        ManifestFile().save(manifest, ManifestFile().location(root))
        return project

    def paths(self, project: RulePackProject) -> List[str]:
        manifest = ManifestFile().read(project.root)
        assert manifest is not None
        return [entry.path for entry in manifest.files]

    @pytest.mark.parametrize("rule", ["one-class-per-file", "python:one-class-per-file"])
    def test_a_rule_of_the_python_pack_turned_off_leaves_its_scanner_and_its_manifest_entry(
        self, tmp_path: Path, rule: str
    ) -> None:
        project = self.project(tmp_path / "project")

        code = a_removal(project)[0].off(rule, REASON)

        assert code == ExitCode.SUCCESS
        assert not project.exists(self.ONE)
        assert project.exists(self.TWO)
        assert self.paths(project) == [self.TWO]

    def test_its_reason_is_recorded_in_a_pack_entry_named_python_with_the_source_registry(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")

        a_removal(project)[0].off("one-class-per-file", REASON)

        entries = packs_of(project)
        assert len(entries) == 1
        assert entries[0]["name"] == "python"
        assert entries[0]["source"] == "registry"
        assert entries[0]["version"] == PackageVersion().read()
        assert entries[0]["off"] == [{"rule": "one-class-per-file", "reason": REASON}]

    def test_a_second_rule_joins_the_same_entry_and_the_other_rules_stay(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        a_removal(project)[0].off("one-class-per-file", REASON)

        code = a_removal(project)[0].off("files-per-folder", "Other reason.")

        assert code == ExitCode.SUCCESS
        entries = packs_of(project)
        assert len(entries) == 1
        assert entries[0]["off"] == [
            {"rule": "one-class-per-file", "reason": REASON},
            {"rule": "files-per-folder", "reason": "Other reason."},
        ]
        assert self.paths(project) == []

    def test_the_other_rules_of_the_language_stay(self, tmp_path: Path) -> None:
        project = self.project(tmp_path / "project")
        before = project.snapshot()

        RulePackRemoval(project.root, console=project.console()[0]).off("one-class-per-file", REASON)

        assert project.read(self.TWO) == before[self.TWO].decode("utf-8")
