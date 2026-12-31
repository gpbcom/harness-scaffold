from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.digest.digest import FolderDigest
from hscaffold.model.core.config.company.reference.reference import CompanyReference


class CompanyProject:
    """A project root with a company configuration in its pack store and its pin in hscaffold.lock."""

    URL: ClassVar[str] = "https://git.example.com/acme/company.git"
    VERSION: ClassVar[str] = "v1.2.0"
    NAME: ClassVar[str] = "acme"

    def __init__(self, root: Path) -> None:
        self.root = root

    @property
    def folder(self) -> Path:
        return self.root / ".hscaffold" / "packs" / "company" / self.NAME

    @property
    def source(self) -> str:
        return f"{self.URL}@{self.VERSION}"

    @property
    def reference(self) -> CompanyReference:
        return CompanyReference.model_validate(self.source)

    def a_pin(self, **changes: str) -> Dict[str, str]:
        pin = {
            "kind": "company",
            "name": self.NAME,
            "source": self.URL,
            "version": self.VERSION,
            "engine": ">=0.4,<0.6",
            "signature": "ssh:SHA256:abc",
            "hash": FolderDigest().hash_of(self.folder),
        }
        return {**pin, **changes}

    def write_lock(self, pins: Optional[List[Dict[str, str]]] = None) -> None:
        packs = [self.a_pin()] if pins is None else pins
        (self.root / "hscaffold.lock").write_text(yaml.safe_dump({"packs": packs}), encoding="utf-8")

    def write_raw(self, content: bytes) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "harness.yaml").write_bytes(content)

    def write_override(self, name: str = "rules.md") -> None:
        (self.folder / "overrides").mkdir(parents=True, exist_ok=True)
        (self.folder / "overrides" / name).write_text("Company text.\n", encoding="utf-8")

    def install(self, data: Dict[str, JsonValue], overrides: bool = False) -> CompanyProject:
        self.write_raw(yaml.safe_dump(data).encode("utf-8"))
        if overrides:
            self.write_override()
        self.write_lock()
        return self


@pytest.fixture
def company_project(tmp_path: Path) -> CompanyProject:
    return CompanyProject(tmp_path)
