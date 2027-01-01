from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from pathlib import Path
from typing import ClassVar, List, Optional

import pytest
import yaml

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.verdict.fingerprint.suite.suite import SuiteFingerprint


class TestSuiteFingerprint:
    HARNESS: ClassVar[bytes] = (
        b"project:\n  name: demo\n"
        b"languages:\n  - python\n"
        b"git:\n  host: github\n  main-branch: main\n  development-branch: develop\n"
        b"project-management:\n  tool: jira\n  site: https://acme.atlassian.net\n  project: PRJ\n"
        b"ai-tools: []\n"
    )
    OVERRIDE: ClassVar[str] = ".hscaffold/overrides/rules/style.md"

    def _write(self, root: Path, name: str, content: bytes) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def _tree(self, root: Path) -> Path:
        self._write(root, "harness.yaml", self.HARNESS)
        self._write(root, self.OVERRIDE, b"Use tabs.\n")
        self._write(root, "pyproject.toml", b'[project]\nname = "demo"\n')
        self._write(root, "uv.lock", b"version = 1\n")
        self._write(root, "README.md", b"# demo\n")
        self._write(root, "src/feature.py", b"VALUE = 1\n")
        return root

    def _config(self, languages: str = "  - python\n") -> HarnessConfig:
        text = self.HARNESS.decode("utf-8").replace("  - python\n", languages)
        return HarnessConfigFile().validate(yaml.safe_load(text))

    def _version(self, installed: Optional[str]) -> PackageVersion:
        class StandInVersion(PackageVersion):
            def read(self) -> str:
                if installed is None:
                    raise PackageNotFoundError(self.DISTRIBUTION)
                return installed

        return StandInVersion()

    def _packs_with_another_command(self) -> PackSet:
        class StandInPythonPack(PythonPack):
            def commands(self, toolchain: str) -> List[ToolchainCommand]:
                first, *others = super().commands(toolchain)
                changed = first.model_copy(update={"arguments": [*first.arguments, "--frozen"]})
                return [changed, *others]

        class StandInPackSet(PackSet):
            def packs(self, config: HarnessConfig) -> List[LanguagePack]:
                return [StandInPythonPack().configured(config)]

        return StandInPackSet()

    def test_the_digest_is_64_lowercase_hexadecimal_characters(self, tmp_path: Path) -> None:
        digest = SuiteFingerprint(self._tree(tmp_path)).digest(self._config())
        assert len(digest) == 64
        assert set(digest) <= set("0123456789abcdef")

    def test_the_same_tree_gives_the_same_digest(self, tmp_path: Path) -> None:
        first = self._tree(tmp_path / "first")
        second = self._tree(tmp_path / "second")
        assert SuiteFingerprint(first).digest(self._config()) == SuiteFingerprint(second).digest(self._config())

    @pytest.mark.parametrize("name", ["harness.yaml", OVERRIDE, "pyproject.toml", "uv.lock"])
    def test_one_changed_byte_of_a_covered_file_changes_the_digest(self, tmp_path: Path, name: str) -> None:
        fingerprint = SuiteFingerprint(self._tree(tmp_path))
        before = fingerprint.digest(self._config())
        content = (tmp_path / name).read_bytes()
        (tmp_path / name).write_bytes(content[:-1] + b" ")
        assert fingerprint.digest(self._config()) != before

    def test_a_new_override_file_changes_the_digest(self, tmp_path: Path) -> None:
        fingerprint = SuiteFingerprint(self._tree(tmp_path))
        before = fingerprint.digest(self._config())
        self._write(tmp_path, ".hscaffold/overrides/rules/extra.md", b"Use spaces.\n")
        assert fingerprint.digest(self._config()) != before

    def test_a_changed_source_file_keeps_the_digest(self, tmp_path: Path) -> None:
        fingerprint = SuiteFingerprint(self._tree(tmp_path))
        before = fingerprint.digest(self._config())
        self._write(tmp_path, "src/feature.py", b"VALUE = 2\n")
        assert fingerprint.digest(self._config()) == before

    def test_another_engine_version_changes_the_digest(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path)
        first = SuiteFingerprint(tree, version=self._version("1.0.0")).digest(self._config())
        second = SuiteFingerprint(tree, version=self._version("1.0.1")).digest(self._config())
        assert first != second

    def test_another_toolchain_of_a_pack_changes_the_digest(self, tmp_path: Path) -> None:
        fingerprint = SuiteFingerprint(self._tree(tmp_path))
        poetry = self._config("  - id: python\n    toolchain: poetry\n")
        assert fingerprint.digest(poetry) != fingerprint.digest(self._config())

    def test_another_command_of_a_pack_changes_the_digest(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path)
        changed = SuiteFingerprint(tree, packs=self._packs_with_another_command()).digest(self._config())
        assert changed != SuiteFingerprint(tree).digest(self._config())

    def test_an_engine_that_is_not_installed_counts_as_the_unknown_version(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path)
        missing = SuiteFingerprint(tree, version=self._version(None)).digest(self._config())
        unknown = SuiteFingerprint(tree, version=self._version(SuiteFingerprint.UNKNOWN_VERSION)).digest(self._config())
        assert missing == unknown

    def test_the_files_are_the_configuration_and_the_existing_root_files_sorted(self, tmp_path: Path) -> None:
        files = SuiteFingerprint(self._tree(tmp_path)).files(self._config())
        assert files == [".hscaffold/overrides/", "harness.yaml", "pyproject.toml", "uv.lock"]

    def test_the_harness_file_and_the_overrides_folder_are_listed_when_absent(self, tmp_path: Path) -> None:
        files = SuiteFingerprint(tmp_path).files(self._config())
        assert files == [".hscaffold/overrides/", "harness.yaml"]

    def test_a_root_file_of_a_language_folder_is_listed(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path)
        self._write(tree, "python/ruff.toml", b"line-length = 120\n")
        self._write(tree, "python/src/pyproject.toml", b"[project]\n")
        files = SuiteFingerprint(tree).files(self._config("  - python\n  - typescript\n"))
        assert "python/ruff.toml" in files
        assert "python/src/pyproject.toml" not in files
        assert files == sorted(set(files))
