from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional

import pytest


class TestSiteLinkCheck:
    ROOT = Path(__file__).resolve().parents[3]
    FOLDER = ROOT / "packaging" / "site"
    SCRIPT = FOLDER / "link.py"

    def _module(self, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
        """Load the script by path, its folder on the path so that it finds its neighbours."""
        monkeypatch.syspath_prepend(str(self.FOLDER))
        spec = importlib.util.spec_from_file_location("link", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _write(self, folder: Path, name: str, text: str = "") -> Path:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _clean_site(self, site: Path) -> None:
        self._write(
            site,
            "index.html",
            '<link href="assets/site.css"><script src="/assets/site.js"></script>'
            '<a href="guide/">Guide</a><a href="guide">Guide</a><a href="#top">Top</a>'
            '<a href="https://example.org/missing">Out</a><a href="mailto:someone@example.org">Mail</a>',
        )
        self._write(site, "guide/index.html", '<a href="../index.html?q=1#top">Home</a><img src="../assets/a%20b.png">')
        self._write(site, "assets/site.css")
        self._write(site, "assets/site.js")
        self._write(site, "assets/a b.png")

    def _broken_site(self, site: Path) -> None:
        self._write(site, "index.html", '<a href="zebra.html">z</a><a href="guide/">g</a><img src="apple.png">')
        self._write(
            site,
            "guide/index.html",
            '<a href="../index.html">ok</a><a href="gone.html?v=2#part">gone</a><a href="../../outside.html">out</a>',
        )
        self._write(site.parent, "outside.html")

    def _run(self, cwd: Path, folder: Optional[str]) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process, with its folder variable only when one is given."""
        assert self.SCRIPT.is_file()
        env: Dict[str, str] = {key: value for key, value in os.environ.items() if not key.startswith("HSCAFFOLD_")}
        if folder is not None:
            env["HSCAFFOLD_SITE_FOLDER"] = folder
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_a_broken_link_reads_as_its_page_then_its_target(self, monkeypatch: pytest.MonkeyPatch) -> None:
        broken = self._module(monkeypatch).BrokenLink(page="guide/a.html", target="b.html#part")

        assert broken.line() == "guide/a.html: b.html#part"

    def test_every_html_page_of_the_site_is_listed_in_order(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        for name in ["index.html", "guide/index.html", "guide/a.html", "b.html", "guide/notes.md", "assets/site.css"]:
            self._write(tmp_path, name)

        pages = self._module(monkeypatch).SiteLinkCheck(tmp_path).pages()

        assert [page.relative_to(tmp_path).as_posix() for page in pages] == [
            "b.html",
            "guide/a.html",
            "guide/index.html",
            "index.html",
        ]

    @pytest.mark.parametrize("method", ["pages", "broken"])
    @pytest.mark.parametrize("name", ["missing", "file.html"])
    def test_a_site_that_is_not_a_folder_is_refused(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str, name: str
    ) -> None:
        self._write(tmp_path, "file.html")
        check = self._module(monkeypatch).SiteLinkCheck(tmp_path / name)

        with pytest.raises(FileNotFoundError):
            getattr(check, method)()

    @pytest.mark.parametrize(
        "target",
        [
            "http://example.org/",
            "https://example.org/a.html",
            "mailto:someone@example.org",
            "data:image/png;base64,AAAA",
            "javascript:void(0)",
            "tel:+441234567890",
            "//example.org/a.js",
            "",
            "#part",
        ],
    )
    def test_a_link_that_leaves_the_site_or_stays_on_the_page_is_not_internal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, target: str
    ) -> None:
        assert self._module(monkeypatch).SiteLinkCheck(tmp_path).internal(target) is False

    @pytest.mark.parametrize("target", ["a.html", "guide/", "../a.html#part", "/assets/site.css", "a.html?q=1", "."])
    def test_a_relative_or_root_relative_link_is_internal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, target: str
    ) -> None:
        assert self._module(monkeypatch).SiteLinkCheck(tmp_path).internal(target) is True

    @pytest.mark.parametrize(
        ("target", "expected"),
        [
            ("b.html", "guide/b.html"),
            ("../b.html", "b.html"),
            ("/b.html", "b.html"),
            ("b.html?q=1", "guide/b.html"),
            ("b.html#part", "guide/b.html"),
            ("b.html?q=1#part", "guide/b.html"),
            ("my%20page.html", "guide/my page.html"),
            ("a%23b.html", "guide/a#b.html"),
            ("absent/", "guide/absent/index.html"),
            ("deep/", "guide/deep/index.html"),
            ("deep", "guide/deep/index.html"),
            ("deep#part", "guide/deep/index.html"),
            ("/", "index.html"),
        ],
    )
    def test_a_link_names_a_file_of_the_site(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, target: str, expected: str
    ) -> None:
        page = self._write(tmp_path, "guide/a.html")
        (tmp_path / "guide" / "deep").mkdir()
        check = self._module(monkeypatch).SiteLinkCheck(tmp_path)

        assert check.resolve(page, target).resolve() == (tmp_path / expected).resolve()

    def test_a_clean_site_has_no_broken_link(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._clean_site(tmp_path)

        assert self._module(monkeypatch).SiteLinkCheck(tmp_path).broken() == []

    def test_missing_files_and_links_leaving_the_site_are_broken_by_page_then_appearance(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        site = tmp_path / "site"
        self._broken_site(site)
        module = self._module(monkeypatch)

        assert module.SiteLinkCheck(site).broken() == [
            module.BrokenLink("guide/index.html", "gone.html?v=2#part"),
            module.BrokenLink("guide/index.html", "../../outside.html"),
            module.BrokenLink("index.html", "zebra.html"),
            module.BrokenLink("index.html", "apple.png"),
        ]

    def test_a_folder_without_an_index_page_is_a_broken_link(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._write(tmp_path, "index.html", '<a href="assets/">Assets</a>')
        self._write(tmp_path, "assets/site.css")
        module = self._module(monkeypatch)

        assert module.SiteLinkCheck(tmp_path).broken() == [module.BrokenLink("index.html", "assets/")]

    def test_the_command_succeeds_on_a_clean_site(self, tmp_path: Path) -> None:
        self._clean_site(tmp_path / "built")

        result = self._run(tmp_path, str(tmp_path / "built"))

        assert result.returncode == 0, result.stderr
        assert len(result.stdout.splitlines()) == 1

    def test_the_command_prints_each_broken_link_then_one_sentence_and_fails(self, tmp_path: Path) -> None:
        self._broken_site(tmp_path / "built")

        result = self._run(tmp_path, str(tmp_path / "built"))

        lines: List[str] = result.stdout.splitlines()
        assert result.returncode == 1, result.stderr
        assert lines[:-1] == [
            "guide/index.html: gone.html?v=2#part",
            "guide/index.html: ../../outside.html",
            "index.html: zebra.html",
            "index.html: apple.png",
        ]
        assert lines[-1].endswith(".")

    def test_the_command_refuses_a_missing_folder(self, tmp_path: Path) -> None:
        result = self._run(tmp_path, str(tmp_path / "missing"))

        assert result.returncode == 2, result.stderr
        assert "Traceback" not in result.stderr

    @pytest.mark.parametrize(("page", "status"), [('<a href="index.html">ok</a>', 0), ('<a href="no.html">no</a>', 1)])
    def test_the_command_checks_the_folder_site_of_the_working_folder_by_default(
        self, tmp_path: Path, page: str, status: int
    ) -> None:
        self._write(tmp_path, "site/index.html", page)

        result = self._run(tmp_path, None)

        assert result.returncode == status, result.stderr
