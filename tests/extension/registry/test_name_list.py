from __future__ import annotations

import ast
from pathlib import Path
from typing import List, Set


class TestNameList:
    ROOT = Path(__file__).resolve().parents[3]
    SOURCE = ROOT / "src" / "hscaffold"

    def first_party_names(self) -> Set[str]:
        names: Set[str] = set()
        for folder in (self.SOURCE / "extension" / "pack").iterdir():
            if (folder / "__init__.py").is_file():
                names.add(folder.name)
        for kind in (self.SOURCE / "extension" / "adapter").iterdir():
            if not kind.is_dir():
                continue
            for folder in kind.iterdir():
                if (folder / "__init__.py").is_file():
                    names.add(folder.name)
        return names

    def registry_files(self) -> List[Path]:
        files: List[Path] = []
        for folder in (self.SOURCE / "extension" / "registry", self.SOURCE / "model" / "extension" / "registry"):
            files.extend(sorted(folder.rglob("*.py")))
        return files

    def test_the_first_party_names_are_found_in_the_repository(self) -> None:
        assert self.first_party_names()

    def test_the_registry_module_is_among_the_parsed_files(self) -> None:
        assert self.SOURCE / "extension" / "registry" / "registry.py" in self.registry_files()

    def test_the_registry_code_holds_no_name_of_a_pack_or_an_adapter(self) -> None:
        names = self.first_party_names()
        found: List[str] = []
        for path in self.registry_files():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in names:
                    found.append(f"{path.relative_to(self.ROOT)}:{node.lineno}: {node.value!r}")
        assert found == []
