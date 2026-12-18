from __future__ import annotations

import ast
from pathlib import Path
from typing import List, Set

import yaml


class TestLoggerPackages:
    ROOT = Path(__file__).resolve().parents[3]

    def _frozen_packages(self) -> Set[str]:
        """Return the packages FreezeSetup freezes whole, read from its source as cx_Freeze is not installed here."""
        tree = ast.parse((self.ROOT / "packaging" / "freeze" / "freeze_setup.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "PACKAGES":
                assert isinstance(node.value, ast.Tuple)
                return {
                    element.value
                    for element in node.value.elts
                    if isinstance(element, ast.Constant) and isinstance(element.value, str)
                }
        raise AssertionError("FreezeSetup has no PACKAGES constant.")

    def _named_modules(self) -> List[str]:
        """Return the dotted names conf/logger.yaml loads by text: its factories and its handler classes."""
        with (self.ROOT / "src" / "hscaffold" / "conf" / "logger.yaml").open(encoding="utf-8") as handle:
            config = yaml.safe_load(handle)
        names: List[str] = []
        for section in ("filters", "formatters", "handlers"):
            for entry in config.get(section, {}).values():
                for key in ("()", "class"):
                    if isinstance(entry.get(key), str):
                        names.append(entry[key])
        return names

    def test_the_logger_configuration_names_some_modules(self) -> None:
        assert self._named_modules()

    def test_every_package_the_logger_configuration_names_is_frozen(self) -> None:
        frozen = self._frozen_packages()
        missing = sorted({name.split(".")[0] for name in self._named_modules()} - frozen)

        assert missing == []
