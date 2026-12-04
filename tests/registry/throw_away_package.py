from __future__ import annotations

# Standard library imports
import importlib
from pathlib import Path
from typing import Dict, List, Tuple


class ThrowAwayPackage:
    """A package written into a folder the way an installer does, with no pip, no uv and no network."""

    def __init__(self, site: Path, package: str, version: str = "1.0.0") -> None:
        self.site = site
        self.package = package
        self.version = version
        self.declared: List[Tuple[str, str, str]] = []
        self.modules: Dict[str, str] = {}

    ############################
    # Publicly Exposed Methods #
    ############################

    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage:
        """Add one entry point line to the package."""
        self.declared.append((group, name, target))
        return self

    def module(self, module: str, source: str) -> ThrowAwayPackage:
        """Write ``<site>/<module>.py`` with the source."""
        self.modules[module] = source
        (self.site / f"{module}.py").write_text(source, encoding="utf-8")
        return self

    def install(self) -> None:
        """Write the dist-info folder of the package, then drop the import caches."""
        dist_info = self.site / f"{self.package.replace('-', '_')}-{self.version}.dist-info"
        dist_info.mkdir(parents=True, exist_ok=True)
        metadata = f"Metadata-Version: 2.1\nName: {self.package}\nVersion: {self.version}\n"
        (dist_info / "METADATA").write_text(metadata, encoding="utf-8")
        groups: Dict[str, List[str]] = {}
        for group, name, target in self.declared:
            groups.setdefault(group, []).append(f"{name} = {target}")
        sections = [f"[{group}]\n" + "\n".join(lines) + "\n" for group, lines in groups.items()]
        (dist_info / "entry_points.txt").write_text("\n".join(sections), encoding="utf-8")
        importlib.invalidate_caches()
