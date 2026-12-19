from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Dict, List

import pytest

from tests.packaging.freeze.binary.helpers import frozen_build


class TestFrozenTemplates:
    ROOT = Path(__file__).resolve().parents[4]
    SOURCE = ROOT / "src" / "hscaffold" / "conf"
    PREFIX = "hscaffold.extension."

    def _owners(self) -> List[str]:
        text = (self.ROOT / "pyproject.toml").read_text(encoding="utf-8")
        groups = tomllib.loads(text)["project"]["entry-points"]
        owners: List[str] = []
        for group, entries in groups.items():
            if not group.startswith("hscaffold."):
                continue
            for target in entries.values():
                module = target.split(":")[0]
                if not module.startswith(self.PREFIX):
                    continue
                parts = module[len(self.PREFIX) :].split(".")
                if parts[0] == "pack":
                    owners.append(f"pack/{parts[1]}")
                elif parts[0] == "adapter":
                    owners.append(f"adapter/{parts[1]}/{parts[2]}")
        return sorted(set(owners))

    def _files(self, root: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()
        }

    def test_every_configuration_and_template_file_is_in_the_frozen_build(self, tmp_path: Path) -> None:
        build = frozen_build(tmp_path)
        frozen = self._files(build / "lib" / "hscaffold" / "conf")
        for name, content in self._files(self.SOURCE).items():
            assert name in frozen, name
            assert frozen[name] == content, name

    def test_the_owners_of_the_registry_are_found_in_the_source_templates(self) -> None:
        assert any((self.SOURCE / "templates" / owner).is_dir() for owner in self._owners())

    def test_every_pack_and_adapter_with_templates_has_them_in_the_frozen_build(self, tmp_path: Path) -> None:
        build = frozen_build(tmp_path)
        owners = [owner for owner in self._owners() if (self.SOURCE / "templates" / owner).is_dir()]
        if not owners:
            pytest.fail("No pack or adapter of the registry has a templates folder.")
        for owner in owners:
            assert (build / "lib" / "hscaffold" / "conf" / "templates" / owner).is_dir(), owner
