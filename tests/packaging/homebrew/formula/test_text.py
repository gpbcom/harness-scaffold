from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType
from typing import List, Optional, Tuple, Union

import pytest


class TestHomebrewFormula:
    ROOT = Path(__file__).resolve().parents[4]
    SCRIPT = ROOT / "packaging" / "homebrew" / "formula.py"
    VERSION = "1.2.3"
    SUM = "ab" * 32
    PLATFORMS = ["macos-arm64", "macos-x86_64", "linux-arm64", "linux-x86_64"]
    BLOCKS = {
        "macos-arm64": ("on_macos do", "on_arm do"),
        "macos-x86_64": ("on_macos do", "on_intel do"),
        "linux-arm64": ("on_linux do", "on_arm do"),
        "linux-x86_64": ("on_linux do", "on_intel do"),
    }

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("formula", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _name(self, platform: str, version: Optional[str] = None) -> str:
        """Return the archive name of a platform."""
        return f"hscaffold-{version or self.VERSION}-{platform}.tar.gz"

    def _sums(self, tmp_path: Path, content: str) -> Path:
        """Write a SHA256SUMS file."""
        path = tmp_path / "SHA256SUMS"
        path.write_text(content, encoding="utf-8")
        return path

    def _full_sums(self, tmp_path: Path) -> Path:
        """Write a SHA256SUMS file listing the four archives, the sum of each platform being distinct."""
        lines = [f"{index:x}" * 64 + f"  {self._name(platform)}" for index, platform in enumerate(self.PLATFORMS, 1)]
        return self._sums(tmp_path, "\n".join(lines) + "\n")

    def _formula(self, sums: Path, **kwargs: Union[Path, str, None]) -> ModuleType:
        """Build the formula under test."""
        return self._module().HomebrewFormula(self.VERSION, sums, **kwargs)

    def test_the_four_archives_of_the_version_are_kept_in_platform_order(self, tmp_path: Path) -> None:
        upper = "AB" * 32
        content = (
            f"{self.SUM}  hscaffold-{self.VERSION}-windows-x86_64.zip\n"
            "\n"
            f"{upper}  {self._name('linux-x86_64')}\n"
            f"{self.SUM} *{self._name('macos-arm64')}\n"
            f"{self.SUM}  harness_scaffold-{self.VERSION}-py3-none-any.whl\n"
            f"{self.SUM}  harness_scaffold-{self.VERSION}.tar.gz\n"
            f"{self.SUM}  {self._name('macos-x86_64', '9.9.9')}\n"
            f"{self.SUM}  {self._name('linux-arm64')}\n"
            "   \n"
            f"{self.SUM}  {self._name('macos-x86_64')}\n"
        )
        archives = self._formula(self._sums(tmp_path, content)).archives()
        assert [archive.platform for archive in archives] == self.PLATFORMS
        assert [archive.name for archive in archives] == [self._name(platform) for platform in self.PLATFORMS]
        assert [archive.sha256 for archive in archives] == [self.SUM] * len(self.PLATFORMS)

    def test_each_archive_is_a_homebrew_archive_model(self, tmp_path: Path) -> None:
        archives = self._formula(self._full_sums(tmp_path)).archives()
        assert isinstance(archives, list)
        assert [type(archive).__name__ for archive in archives] == ["HomebrewArchive"] * len(self.PLATFORMS)

    def test_only_the_listed_platforms_are_returned(self, tmp_path: Path) -> None:
        sums = self._sums(tmp_path, f"{self.SUM}  {self._name('linux-x86_64')}\n")
        archives = self._formula(sums).archives()
        assert [(archive.platform, archive.name, archive.sha256) for archive in archives] == [
            ("linux-x86_64", self._name("linux-x86_64"), self.SUM)
        ]

    @pytest.mark.parametrize(
        "line",
        [
            "a" * 63 + "  hscaffold-1.2.3-linux-x86_64.tar.gz",
            "z" * 64 + "  hscaffold-1.2.3-linux-x86_64.tar.gz",
            "a" * 64,
            "a" * 64 + " ",
        ],
    )
    def test_a_malformed_line_is_refused(self, tmp_path: Path, line: str) -> None:
        content = f"{self.SUM}  {self._name('macos-arm64')}\n{line}\n"
        with pytest.raises(ValueError, match=r".+"):
            self._formula(self._sums(tmp_path, content)).archives()

    def test_no_archive_of_the_version_is_refused(self, tmp_path: Path) -> None:
        content = (
            f"{self.SUM}  {self._name('macos-arm64', '9.9.9')}\n"
            f"{self.SUM}  hscaffold-{self.VERSION}-windows-x86_64.zip\n"
        )
        with pytest.raises(ValueError, match=r".+"):
            self._formula(self._sums(tmp_path, content)).archives()

    @pytest.mark.parametrize("version", ["", "   "])
    def test_a_blank_version_is_refused(self, tmp_path: Path, version: str) -> None:
        sums = self._full_sums(tmp_path)
        with pytest.raises(ValueError, match=r".+"):
            self._module().HomebrewFormula(version, sums).archives()

    def test_a_missing_sums_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            self._formula(tmp_path / "missing").archives()

    @pytest.mark.parametrize(
        "line",
        [
            "class Hscaffold < Formula",
            f'version "{VERSION}"',
            'license "Apache-2.0"',
            'homepage "https://github.com/gpbcom/harness-scaffold"',
            'bin.write_exec_script libexec/"hscaffold"',
            "test do",
            "hscaffold --version",
        ],
    )
    def test_the_formula_holds_its_fixed_lines(self, tmp_path: Path, line: str) -> None:
        text = self._formula(self._full_sums(tmp_path)).text()
        assert line in text

    def test_each_archive_has_its_url_then_its_sum_inside_its_blocks(self, tmp_path: Path) -> None:
        base_url = "https://example.org/dl"
        sums = self._full_sums(tmp_path)
        lines: List[str] = self._formula(sums, base_url=base_url).text().splitlines()
        archives: List[Tuple[str, str, str]] = [
            (archive.platform, archive.name, archive.sha256) for archive in self._formula(sums).archives()
        ]
        assert len(archives) == len(self.PLATFORMS)
        for platform, name, digest in archives:
            index = lines.index(f'      url "{base_url}/{name}"')
            following = [line for line in lines[index + 1 :] if line.strip()]
            assert following[0].strip() == f'sha256 "{digest}"'
            indent = len(lines[index]) - len(lines[index].lstrip())
            enclosing: List[str] = []
            for line in reversed(lines[:index]):
                current = len(line) - len(line.lstrip())
                if line.strip() and current < indent:
                    indent = current
                    if line.strip().startswith("on_"):
                        enclosing.append(line.strip())
            os_block, arch_block = self.BLOCKS[platform]
            assert enclosing == [arch_block, os_block]

    def test_a_single_platform_gives_only_its_blocks(self, tmp_path: Path) -> None:
        sums = self._sums(tmp_path, f"{self.SUM}  {self._name('linux-x86_64')}\n")
        formula = self._formula(sums, base_url="https://example.org/dl")
        text = formula.text()
        assert "on_macos" not in text
        assert "on_arm" not in text
        block = "\n".join(
            [
                "  on_linux do",
                "    on_intel do",
                f'      url "https://example.org/dl/{self._name("linux-x86_64")}"',
                f'      sha256 "{self.SUM}"',
                "    end",
                "  end",
            ]
        )
        assert f"\n\n{block}\n\n" in text

    def test_the_default_base_url_is_the_github_release(self, tmp_path: Path) -> None:
        text = self._formula(self._full_sums(tmp_path)).text()
        prefix = f"https://github.com/gpbcom/harness-scaffold/releases/download/v{self.VERSION}/"
        for platform in self.PLATFORMS:
            assert f'url "{prefix}{self._name(platform)}"' in text

    def test_a_trailing_slash_of_the_base_url_is_stripped(self, tmp_path: Path) -> None:
        text = self._formula(self._full_sums(tmp_path), base_url="https://example.org/dl/").text()
        assert f'url "https://example.org/dl/{self._name("macos-arm64")}"' in text

    def test_writing_creates_the_folder_and_the_file_with_one_final_newline(self, tmp_path: Path) -> None:
        formula = self._formula(self._full_sums(tmp_path))
        folder = tmp_path / "a" / "b"
        path = formula.write(folder)
        assert path == folder / "hscaffold.rb"
        content = path.read_bytes().decode("utf-8")
        assert content == formula.text().rstrip("\n") + "\n"
        assert not content.endswith("\n\n")

    def test_writing_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        formula = self._formula(self._full_sums(tmp_path))
        first = formula.write(tmp_path / "out").read_bytes()
        second = formula.write(tmp_path / "out").read_bytes()
        assert first == second

    def test_a_missing_template_is_refused(self, tmp_path: Path) -> None:
        formula = self._formula(self._full_sums(tmp_path), template=tmp_path / "missing.template")
        with pytest.raises(FileNotFoundError):
            formula.text()

    def test_the_real_template_leaves_no_placeholder(self, tmp_path: Path) -> None:
        assert "$" not in self._formula(self._full_sums(tmp_path)).text()
