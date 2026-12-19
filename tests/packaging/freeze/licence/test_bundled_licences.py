from __future__ import annotations

import importlib
import importlib.util
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional, Tuple

import pytest


class TestBundledLicences:
    ROOT = Path(__file__).resolve().parents[4]
    LICENCE_TEXT = "Apache License\nVersion 2.0\n"

    def _module(self) -> ModuleType:
        """Load the script by path, as the frozen build runs it."""
        spec = importlib.util.spec_from_file_location(
            "bundled_licences_under_test", self.ROOT / "packaging" / "freeze" / "bundled_licences.py"
        )
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _install(
        self,
        site: Path,
        name: str,
        version: str = "1.0",
        requires: Optional[List[str]] = None,
        expression: Optional[str] = None,
        licence: Optional[str] = None,
        classifiers: Optional[List[str]] = None,
        files: Optional[Dict[str, str]] = None,
        declare_files: bool = True,
    ) -> None:
        """Write one fake distribution into the site folder."""
        info = site / f"{name.replace('-', '_')}-{version}.dist-info"
        info.mkdir(parents=True)
        lines = ["Metadata-Version: 2.4", f"Name: {name}", f"Version: {version}"]
        lines.extend(f"Requires-Dist: {requirement}" for requirement in requires or [])
        if expression is not None:
            lines.append(f"License-Expression: {expression}")
        if licence is not None:
            lines.append(f"License: {licence}")
        lines.extend(f"Classifier: {classifier}" for classifier in classifiers or [])
        for file_name, text in (files or {}).items():
            if declare_files:
                lines.append(f"License-File: {file_name}")
            (info / file_name).write_text(text, encoding="utf-8")
        (info / "METADATA").write_text("\n".join(lines) + "\n\n", encoding="utf-8")

    def _licences(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Tuple[ModuleType, Path, Path]:
        """Return the module, the site folder and a root holding LICENSE and build/freeze."""
        site = tmp_path / "site"
        site.mkdir()
        root = tmp_path / "root"
        (root / "build" / "freeze").mkdir(parents=True)
        (root / "LICENSE").write_bytes(self.LICENCE_TEXT.encode("utf-8"))
        monkeypatch.syspath_prepend(str(site))
        importlib.invalidate_caches()
        return self._module(), site, root

    def _tree(self, folder: Path) -> Dict[str, bytes]:
        """Return every file under a folder with its bytes."""
        return {
            str(path.relative_to(folder)): path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file()
        }

    def test_distributions_follow_the_requirements_transitively(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(
            site, "fake-engine", requires=["Zeta_Lib>=1", "alpha.lib", "ghost-lib", "extra-lib; extra == 'dev'"]
        )
        self._install(site, "Zeta_Lib", requires=["mid-lib", "alpha.lib", "fake-engine"])
        self._install(site, "alpha.lib")
        self._install(site, "mid-lib", requires=["alpha-lib"])
        self._install(site, "extra-lib")
        assert module.BundledLicences(root=root, distribution="fake-engine").distributions() == [
            "alpha-lib",
            "mid-lib",
            "zeta-lib",
        ]

    def test_the_licence_prefers_the_expression_then_the_licence_line_then_the_classifiers(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine")
        self._install(site, "with-expression", expression="MIT", licence="BSD-3-Clause")
        self._install(site, "with-line", licence="BSD-3-Clause\nsecond line")
        self._install(
            site,
            "with-classifiers",
            classifiers=[
                "License :: OSI Approved :: MIT License",
                "License :: OSI Approved :: Apache Software License",
            ],
        )
        self._install(site, "with-nothing")
        built = module.BundledLicences(root=root, distribution="fake-engine")
        assert built.licence("with-expression") == "MIT"
        assert built.licence("with-line") == "BSD-3-Clause"
        assert built.licence("with-classifiers") == (
            "License :: OSI Approved :: MIT License; License :: OSI Approved :: Apache Software License"
        )
        assert built.licence("with-nothing") == ""

    def test_files_list_the_declared_licence_files_sorted_by_name(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine")
        self._install(site, "declared", files={"NOTICE": "n", "LICENSE": "l", "AUTHORS": "a"})
        found = module.BundledLicences(root=root, distribution="fake-engine").files("declared")
        assert [path.name for path in found] == ["AUTHORS", "LICENSE", "NOTICE"]
        assert all(path.is_absolute() for path in found)

    def test_files_fall_back_to_the_licence_named_files_of_the_dist_info(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine")
        self._install(
            site,
            "undeclared",
            files={"licence.txt": "a", "COPYING.md": "b", "Notice": "c", "LICENSE": "d", "README": "e"},
            declare_files=False,
        )
        found = module.BundledLicences(root=root, distribution="fake-engine").files("undeclared")
        assert sorted(path.name for path in found) == ["COPYING.md", "LICENSE", "Notice", "licence.txt"]

    @pytest.mark.parametrize(
        ("expression", "classifiers"),
        [
            ("GPL-3.0-only", None),
            ("LGPL-2.1-or-later", None),
            ("AGPL-3.0", None),
            (None, ["License :: OSI Approved :: GNU General Public License v3 (GPLv3)"]),
        ],
    )
    def test_a_copyleft_dependency_is_named(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        expression: Optional[str],
        classifiers: Optional[List[str]],
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine", requires=["copyleft-lib", "free-lib"])
        self._install(site, "copyleft-lib", expression=expression, classifiers=classifiers)
        self._install(site, "free-lib", expression="MIT")
        assert module.BundledLicences(root=root, distribution="fake-engine").copyleft() == ["copyleft-lib"]

    @pytest.mark.parametrize("expression", ["MIT", "BSD-3-Clause", "Apache-2.0"])
    def test_a_permissive_dependency_is_not_named(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, expression: str
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine", requires=["free-lib"])
        self._install(site, "free-lib", expression=expression)
        assert module.BundledLicences(root=root, distribution="fake-engine").copyleft() == []

    def test_write_copies_the_licence_and_each_dependency_files(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine", requires=["lib-a", "lib-b"])
        self._install(site, "lib-a", expression="MIT", files={"LICENSE": "licence a", "NOTICE": "notice a"})
        self._install(site, "lib-b", expression="BSD-3-Clause", files={"LICENSE.txt": "licence b"})
        target = root / "build" / "freeze"
        written = module.BundledLicences(root=root, distribution="fake-engine").write()
        assert (target / "LICENSE").read_bytes() == (root / "LICENSE").read_bytes()
        assert (target / "licences" / "lib-a" / "LICENSE").read_text(encoding="utf-8") == "licence a"
        assert (target / "licences" / "lib-a" / "NOTICE").read_text(encoding="utf-8") == "notice a"
        assert (target / "licences" / "lib-b" / "LICENSE.txt").read_text(encoding="utf-8") == "licence b"
        assert written == sorted(written)
        assert target / "licences" / "lib-b" / "LICENSE.txt" in written
        assert target / "LICENSE" in written

    def test_a_dependency_without_a_file_gets_a_notice_with_its_declared_licence(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine", requires=["bare-lib"])
        self._install(site, "bare-lib", version="2.3", expression="MIT")
        module.BundledLicences(root=root, distribution="fake-engine").write(target=root / "build" / "freeze")
        notice = root / "build" / "freeze" / "licences" / "bare-lib" / "NOTICE"
        assert notice.read_text(encoding="utf-8") == "bare-lib 2.3\nLicence: MIT\n"

    def test_write_refuses_a_copyleft_dependency_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine", requires=["lib-a", "bad-lib"])
        self._install(site, "lib-a", expression="MIT", files={"LICENSE": "a"})
        self._install(site, "bad-lib", version="4.5", expression="GPL-3.0-only", files={"LICENSE": "b"})
        with pytest.raises(ValueError, match=r"bad-lib.*4\.5.*GPL-3\.0-only"):
            module.BundledLicences(root=root, distribution="fake-engine").write()
        assert list((root / "build" / "freeze").iterdir()) == []

    def test_write_refuses_a_dependency_with_no_file_and_no_licence(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine", requires=["lib-a", "silent-lib"])
        self._install(site, "lib-a", expression="MIT", files={"LICENSE": "a"})
        self._install(site, "silent-lib", version="7.1")
        with pytest.raises(ValueError, match=r"silent-lib.*7\.1"):
            module.BundledLicences(root=root, distribution="fake-engine").write()
        assert list((root / "build" / "freeze").iterdir()) == []

    def test_write_twice_gives_the_same_tree_and_drops_a_stale_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine", requires=["lib-a"])
        self._install(site, "lib-a", expression="MIT", files={"LICENSE": "a"})
        target = root / "build" / "freeze"
        stale = target / "licences" / "old-lib"
        stale.mkdir(parents=True)
        (stale / "LICENSE").write_text("old", encoding="utf-8")
        built = module.BundledLicences(root=root, distribution="fake-engine")
        first_written = built.write()
        first = self._tree(target)
        second_written = built.write()
        assert self._tree(target) == first
        assert second_written == first_written
        assert not stale.exists()

    @pytest.mark.parametrize("missing", ["LICENSE", "build/freeze"])
    def test_write_needs_the_licence_and_the_target_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, missing: str
    ) -> None:
        module, site, root = self._licences(tmp_path, monkeypatch)
        self._install(site, "fake-engine")
        gone = root / missing
        if gone.is_dir():
            gone.rmdir()
        else:
            gone.unlink()
        with pytest.raises(FileNotFoundError):
            module.BundledLicences(root=root, distribution="fake-engine").write()

    def test_the_real_environment_has_no_copyleft_dependency(self) -> None:
        built = self._module().BundledLicences()
        assert built.copyleft() == []
        assert {"pydantic", "typer", "pyyaml"} <= set(built.distributions())
