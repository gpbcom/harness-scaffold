from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import Dict, List, Tuple

from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.module.setup.generation.step.file.file import StepFiles
from tests.module.setup.generation.step.file.fake_pack import FakePack


class TestCompanyLayers:
    COMPANY_PATH = ".hscaffold/packs/company/acme/overrides/README.md"
    PROJECT_PATH = ".hscaffold/overrides/README.md"
    EXTEND = b"<!-- hscaffold-override: extend -->\n"

    def _config(self, extends: bool = True) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "acme-api"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if extends:
            data["extends"] = "https://example.invalid/acme.git@v1.0.0"
        return HarnessConfigFile().validate(data)

    def _write(self, root: Path, path: str, content: bytes) -> None:
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content)

    def _company(self, root: Path, override: bytes = b"company\n") -> None:
        folder = PackStore(root).folder(PackKind.COMPANY, "acme")
        self._write(root, self.COMPANY_PATH, override)
        self._write(folder, "harness.yaml", b"{}\n")
        pin = PackPin(
            kind=PackKind.COMPANY,
            name="acme",
            source="https://example.invalid/acme.git",
            version="v1.0.0",
            engine=">=0",
            signature="ssh:SHA256:abc",
            hash=PackStore(root).hash_of(folder),
        )
        PackLockFile().write(root, PackLock(packs=[pin]))

    def _layer(self, root: Path, path: str) -> OverrideLayer:
        return OverrideLayer(path=path, hash=f"sha256:{sha256((root / path).read_bytes()).hexdigest()}")

    def _render(self, root: Path, extends: bool = True) -> Tuple[ManagedFile, bytes]:
        files: List[Tuple[ManagedFile, bytes]] = StepFiles("0.1.0").render_skeleton(
            self._config(extends), FakePack(only_readme=True), ["."], root
        )
        assert len(files) == 1
        return files[0]

    def test_a_company_override_is_merged_and_recorded_but_is_no_project_override(self, tmp_path: Path) -> None:
        self._company(tmp_path)
        managed, content = self._render(tmp_path)
        assert content == b"company\n"
        assert managed.override is None
        assert managed.layers == [self._layer(tmp_path, self.COMPANY_PATH)]

    def test_a_project_replace_wins_whole_and_is_the_only_layer(self, tmp_path: Path) -> None:
        self._company(tmp_path)
        self._write(tmp_path, self.PROJECT_PATH, b"mine\n")
        managed, content = self._render(tmp_path)
        assert content == b"mine\n"
        assert managed.override == self.PROJECT_PATH
        assert managed.layers == [self._layer(tmp_path, self.PROJECT_PATH)]

    def test_a_project_extend_goes_on_top_of_the_company_and_both_are_recorded(self, tmp_path: Path) -> None:
        self._company(tmp_path)
        self._write(tmp_path, self.PROJECT_PATH, self.EXTEND + b"mine\n")
        managed, content = self._render(tmp_path)
        assert content.index(b"company") < content.index(b"mine")
        assert b"hscaffold-override" not in content
        assert managed.override == self.PROJECT_PATH
        assert managed.layers == [
            self._layer(tmp_path, self.COMPANY_PATH),
            self._layer(tmp_path, self.PROJECT_PATH),
        ]

    def test_a_project_without_extends_records_its_override_and_no_layers(self, tmp_path: Path) -> None:
        self._write(tmp_path, self.PROJECT_PATH, b"mine\n")
        managed, content = self._render(tmp_path, extends=False)
        assert content == b"mine\n"
        assert managed.override == self.PROJECT_PATH
        assert managed.layers is None

    def test_a_file_no_level_overrides_records_neither(self, tmp_path: Path) -> None:
        managed, content = self._render(tmp_path, extends=False)
        assert content == b"Welcome to acme-api\n"
        assert managed.override is None
        assert managed.layers is None
