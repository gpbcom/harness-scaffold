from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Iterator, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.module.adoption.scan.language.language import LanguageFinder
from hscaffold.module.adoption.scan.tree.tree import ProjectTree
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestLanguageFinder:
    PACK_SOURCE = (
        "from pathlib import Path\n"
        "from typing import List, Optional\n"
        "from hscaffold.extension.pack.generic.generic import GenericPack\n"
        "from hscaffold.model.extension.pack.recognition.recognition import PackRecognition\n"
        "\n"
        "class CobolPack(GenericPack):\n"
        '    ID = "cobol"\n'
        '    NAME = "Cobol"\n'
        '    EXTENSIONS = (".cbl",)\n'
        "\n"
        "    def recognise(self, folder: Path) -> Optional[PackRecognition]:\n"
        '        if not list(folder.glob("*.cbl")):\n'
        "            return None\n"
        '        return PackRecognition(folders=["."], package_manager="cobc")\n'
        "\n"
        "    def config_files(self) -> List[str]:\n"
        '        return ["*.cfg"]\n'
        "\n"
        "class BrokenPack(GenericPack):\n"
        '    ID = "broken"\n'
        '    NAME = "Broken"\n'
        "\n"
        "    def recognise(self, folder: Path) -> Optional[PackRecognition]:\n"
        '        raise RuntimeError("the pack is broken")\n'
    )

    @pytest.fixture
    def site(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
        site = tmp_path / "site"
        site.mkdir()
        monkeypatch.syspath_prepend(str(site))
        yield site
        root = str(site.resolve())
        for name, module in list(sys.modules.items()):
            file = getattr(module, "__file__", None)
            if file and str(Path(file).resolve()).startswith(root):
                del sys.modules[name]

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        return project

    def _install(self, site: Path) -> None:
        module = f"{site.parent.name}_packs"
        group = RegistryKind.LANGUAGE_PACK.group
        package = ThrowAwayPackage(site, "third-party-packs").module(module, self.PACK_SOURCE)
        package.declare(group, "cobol", f"{module}:CobolPack")
        package.declare(group, "broken", f"{module}:BrokenPack")
        package.install()

    def _by_id(self, findings: List[LanguageFinding], language: str) -> LanguageFinding:
        return next(finding for finding in findings if finding.id == language)

    def test_a_typescript_project_is_found_through_the_shipped_pack(self, project: Path) -> None:
        (project / "package.json").write_text("{}", encoding="utf-8")
        (project / "pnpm-lock.yaml").write_text("", encoding="utf-8")
        (project / "tsconfig.json").write_text("{}", encoding="utf-8")
        finder = LanguageFinder(Registry(), ProjectTree(project))
        finding = self._by_id(finder.find(), "typescript")
        assert finding.name == "TypeScript"
        assert finding.folders == ["."]
        assert finding.package_manager == "pnpm"
        assert "tsconfig.json" in finding.config_files

    def test_a_config_file_of_another_name_is_left_out(self, project: Path) -> None:
        (project / "package.json").write_text("{}", encoding="utf-8")
        (project / "notes.txt").write_text("notes", encoding="utf-8")
        finding = self._by_id(LanguageFinder(Registry(), ProjectTree(project)).find(), "typescript")
        assert "notes.txt" not in finding.config_files

    def test_a_third_party_pack_is_found_like_a_shipped_one(self, site: Path, project: Path) -> None:
        self._install(site)
        (project / "main.cbl").write_text("IDENTIFICATION DIVISION.", encoding="utf-8")
        (project / "build.cfg").write_text("x", encoding="utf-8")
        finding = self._by_id(LanguageFinder(Registry(), ProjectTree(project)).find(), "cobol")
        assert finding.name == "Cobol"
        assert finding.folders == ["."]
        assert finding.package_manager == "cobc"
        assert "build.cfg" in finding.config_files

    def test_a_pack_that_raises_is_a_gap_and_the_others_are_still_listed(self, site: Path, project: Path) -> None:
        self._install(site)
        (project / "main.cbl").write_text("IDENTIFICATION DIVISION.", encoding="utf-8")
        finder = LanguageFinder(Registry(), ProjectTree(project))
        findings = finder.find()
        assert "cobol" in [finding.id for finding in findings]
        assert "broken" not in [finding.id for finding in findings]
        assert [(gap.kind, gap.part, gap.subject) for gap in finder.gaps] == [
            (GapKind.NOT_SCANNED, ScanPart.LANGUAGE, "broken")
        ]

    def test_an_empty_folder_has_no_language_and_no_gap(self, project: Path) -> None:
        finder = LanguageFinder(Registry(), ProjectTree(project))
        assert finder.find() == []
        assert finder.gaps == []
