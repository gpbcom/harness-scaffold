from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.module.rule.pack.exception import SERulePackRuleAmbiguousError
from hscaffold.module.rule.pack.language.language import LanguageRuleFiles
from hscaffold.module.setup.generation.pack.set import PackSet

RULE = "one-class-per-file"
RULE_FILE = "tests/convention/scanner/shape/one_class_per_file.py"
OTHER_RULE = "files-per-folder"
OTHER_FILE = "tests/convention/scanner/shape/files_per_folder.py"


class TestLanguageRuleFiles:
    @staticmethod
    def config(languages: List[str]) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": list(languages),
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfigFile().validate(yaml.safe_load(yaml.safe_dump(data)))

    @staticmethod
    def twin_packs(shared: str) -> PackSet:
        def make(pack_id: str) -> LanguagePack:
            rules = [PackRule(name=shared, statement="Shared.", enforcers=[f"{pack_id}/check.py"])]
            return type(f"{pack_id.title()}Pack", (PythonPack,), {"ID": pack_id, "rules": lambda self: rules})()

        return type("TwinPackSet", (PackSet,), {"packs": lambda self, config: [make("alpha"), make("beta")]})()

    @staticmethod
    def write(root: Path, relative: str) -> Path:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# enforcer\n", encoding="utf-8")
        return path

    @staticmethod
    def write_manifest(root: Path, paths: List[str]) -> Path:
        files: List[JsonValue] = [
            {"path": path, "tool": "claude-code", "kind": "rule", "template": "rules", "hash": "sha256:" + "0" * 64}
            for path in paths
        ]
        data: Dict[str, JsonValue] = {
            "manifest-version": 1,
            "engine-version": "0.1.0",
            "scope": "project",
            "root": ".",
            "files": files,
        }
        manifest_file = ManifestFile()
        location = manifest_file.location(root)
        manifest_file.save(manifest_file.to_model(data), location)
        return location

    @pytest.mark.parametrize("key", [RULE, f"python:{RULE}"])
    def test_a_rule_is_found_by_its_name_and_by_its_key(self, tmp_path: Path, key: str) -> None:
        found = LanguageRuleFiles(tmp_path).find(self.config(["python"]), key)

        assert found == ("python", RULE)

    @pytest.mark.parametrize("key", ["no-such-rule", f"typescript:{RULE}", "python:no-such-rule"])
    def test_an_unknown_rule_gives_none(self, tmp_path: Path, key: str) -> None:
        assert LanguageRuleFiles(tmp_path).find(self.config(["python"]), key) is None

    def test_a_name_in_two_language_packs_is_refused_with_the_two_keys_to_choose_from(self, tmp_path: Path) -> None:
        files = LanguageRuleFiles(tmp_path, packs=self.twin_packs("same-rule"))

        with pytest.raises(SERulePackRuleAmbiguousError) as raised:
            files.find(self.config(["python", "typescript"]), "same-rule")

        text = f"{raised.value.cause} {raised.value.action}"
        assert "alpha:same-rule" in text
        assert "beta:same-rule" in text

    def test_the_key_of_one_pack_is_found_though_the_name_is_in_two(self, tmp_path: Path) -> None:
        files = LanguageRuleFiles(tmp_path, packs=self.twin_packs("same-rule"))

        found = files.find(self.config(["python", "typescript"]), "beta:same-rule")

        assert found == ("beta", "same-rule")

    def test_one_language_has_its_enforcer_files_at_the_root_then_the_manifest(self, tmp_path: Path) -> None:
        paths = LanguageRuleFiles(tmp_path).paths(self.config(["python"]), "python", RULE)

        assert paths == [tmp_path / RULE_FILE, ManifestFile().location(tmp_path)]

    def test_two_languages_have_their_enforcer_files_below_the_folder_of_the_language(self, tmp_path: Path) -> None:
        paths = LanguageRuleFiles(tmp_path).paths(self.config(["python", "typescript"]), "python", RULE)

        assert paths == [tmp_path / "python" / RULE_FILE, ManifestFile().location(tmp_path)]

    def test_remove_deletes_the_enforcer_file_and_its_manifest_entry_only(self, tmp_path: Path) -> None:
        kept = self.write(tmp_path, "src/keep.py")
        other = self.write(tmp_path, OTHER_FILE)
        removed = self.write(tmp_path, RULE_FILE)
        location = self.write_manifest(tmp_path, [RULE_FILE, OTHER_FILE, "src/keep.py"])

        deleted = LanguageRuleFiles(tmp_path).remove(self.config(["python"]), "python", RULE)

        assert deleted == [RULE_FILE]
        assert not removed.exists()
        assert kept.exists()
        assert other.exists()
        manifest = ManifestFile().read(tmp_path)
        assert manifest is not None
        assert sorted(entry.path for entry in manifest.files) == sorted([OTHER_FILE, "src/keep.py"])
        assert location.is_file()

    def test_remove_below_the_folder_of_a_language_gives_the_project_relative_path(self, tmp_path: Path) -> None:
        removed = self.write(tmp_path, f"python/{RULE_FILE}")
        self.write_manifest(tmp_path, [f"python/{RULE_FILE}"])

        deleted = LanguageRuleFiles(tmp_path).remove(self.config(["python", "typescript"]), "python", RULE)

        assert deleted == [f"python/{RULE_FILE}"]
        assert not removed.exists()

    def test_a_project_that_never_ran_init_is_no_error(self, tmp_path: Path) -> None:
        files = LanguageRuleFiles(tmp_path)

        assert files.remove(self.config(["python"]), "python", RULE) == []
        assert not ManifestFile().location(tmp_path).exists()

    def test_a_missing_file_with_a_manifest_still_loses_its_entry_and_gives_what_was_deleted(
        self, tmp_path: Path
    ) -> None:
        self.write_manifest(tmp_path, [RULE_FILE, OTHER_FILE])

        deleted: List[str] = LanguageRuleFiles(tmp_path).remove(self.config(["python"]), "python", RULE)

        manifest = ManifestFile().read(tmp_path)
        assert manifest is not None
        assert [entry.path for entry in manifest.files] == [OTHER_FILE]
        assert deleted == []
