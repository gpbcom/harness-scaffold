from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import yaml
from pydantic import JsonValue

from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.module.setup.interview.catalog.catalog import CatalogFile


class CatalogFolders:
    """Write a small catalogue and its packs to a temporary folder."""

    VERSION = "0.1.0.dev0"

    def __init__(self, root: Path) -> None:
        self.folder = root / "catalogs"
        self.packs_folder = root / "packs"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.packs_folder.mkdir(parents=True, exist_ok=True)

    def functional(self, version: Optional[str] = None) -> Dict[str, JsonValue]:
        return {
            "version": version or self.VERSION,
            "topics": [
                {
                    "id": "FT-01",
                    "part": "functional",
                    "title": "Product and vision",
                    "condition": "always",
                    "sets": ["project.name"],
                    "becomes": ["vision"],
                    "questions": [
                        {
                            "id": "FT-01.1",
                            "text": "What is the product?",
                            "options": [{"label": "A tool", "recommended": True}, {"label": "A service"}],
                        }
                    ],
                },
                {
                    "id": "FT-02",
                    "part": "functional",
                    "title": "Screens",
                    "condition": "gui",
                    "sets": ["gui"],
                    "becomes": ["capability"],
                    "questions": [
                        {
                            "id": "FT-02.1",
                            "text": "Which screens?",
                            "options": [{"label": "One screen", "recommended": True}, {"label": "Many screens"}],
                        }
                    ],
                },
            ],
        }

    def technical(self, version: Optional[str] = None, title: str = "Languages") -> Dict[str, JsonValue]:
        return {
            "version": version or self.VERSION,
            "topics": [
                {
                    "id": "TT-01",
                    "part": "technical",
                    "group": "conventions",
                    "title": title,
                    "condition": "always",
                    "sets": ["languages"],
                    "becomes": ["decision"],
                    "questions": [
                        {
                            "id": "TT-01.1",
                            "text": "Which language?",
                            "options": [{"label": "Python", "recommended": True}, {"label": "Go"}],
                        },
                        {
                            "id": "TT-01.2",
                            "text": "Which tools?",
                            "options": [{"label": "Own tools", "recommended": True}, {"label": "Other tools"}],
                        },
                    ],
                },
                {
                    "id": "TT-02",
                    "part": "technical",
                    "group": "conventions",
                    "title": "Style",
                    "condition": "answer:FT-01",
                    "sets": [],
                    "becomes": ["rule"],
                    "questions": [
                        {
                            "id": "TT-02.1",
                            "text": "Which style?",
                            "options": [{"label": "Strict", "recommended": True}, {"label": "Loose"}],
                        }
                    ],
                },
            ],
        }

    def fragment(self) -> Dict[str, JsonValue]:
        return {
            "topics": [
                {
                    "topic": "TT-01",
                    "options": {"TT-01.2": [{"label": "Demo tool"}]},
                    "questions": [
                        {
                            "id": "TT-01.3",
                            "text": "Which demo option?",
                            "options": [{"label": "Demo A"}, {"label": "Demo B"}],
                        }
                    ],
                }
            ]
        }

    def write_file(self, path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_data(self, path: Path, data: Dict[str, JsonValue]) -> Path:
        return self.write_file(path, yaml.safe_dump(data, sort_keys=False))

    def write_all(self) -> None:
        self.write_data(self.folder / CatalogFile.FUNCTIONAL_FILE, self.functional())
        self.write_data(self.folder / CatalogFile.TECHNICAL_FILE, self.technical())
        self.write_pack("demo", self.fragment())

    def write_pack(self, name: str, data: Optional[Dict[str, JsonValue]] = None) -> Path:
        pack = self.packs_folder / name
        pack.mkdir(parents=True, exist_ok=True)
        if data is not None:
            self.write_data(pack / "interview.yaml", data)
        return pack

    def catalog_file(self) -> CatalogFile:
        return CatalogFile(folder=self.folder, packs_folder=self.packs_folder)

    def load(self, packs: Optional[List[str]] = None) -> Catalog:
        return self.catalog_file().load(packs or [])
