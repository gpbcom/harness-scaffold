from __future__ import annotations

# Standard library imports
import importlib.util
import io
import os
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional

# Third-party imports
import pytest


class TestDistributionMetadata:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging/pypi/metadata.py"
    TARGET = "hscaffold.command.hscaffold:HscaffoldCommand.main"
    WHEEL = "harness_scaffold-1.2.0-py3-none-any.whl"
    SDIST = "harness_scaffold-1.2.0.tar.gz"

    def _load(self) -> ModuleType:
        assert self.SCRIPT.is_file(), f"{self.SCRIPT} is not written yet"
        spec = importlib.util.spec_from_file_location("metadata", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _core(
        self,
        name: Optional[str],
        licence: Optional[str],
        requires_python: Optional[str],
        labels: List[str],
        version: str,
    ) -> str:
        lines = ["Metadata-Version: 2.4"]
        if name is not None:
            lines.append(f"Name: {name}")
        lines.append(f"Version: {version}")
        if licence is not None:
            lines.append(f"License-Expression: {licence}")
        if requires_python is not None:
            lines.append(f"Requires-Python: {requires_python}")
        lines.extend(f"Project-URL: {label}, https://example.org/{label.lower()}" for label in labels)
        return "\n".join(lines) + "\n"

    def _build(
        self,
        folder: Path,
        name: Optional[str] = "harness-scaffold",
        licence: Optional[str] = "Apache-2.0",
        requires_python: Optional[str] = ">=3.11",
        labels: Optional[List[str]] = None,
        wheel_licence: bool = True,
        sdist_licence: bool = True,
        script: Optional[str] = TARGET,
        wheel_version: str = "1.2.0",
        sdist_version: str = "1.2.0",
        build_sdist: bool = True,
    ) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        urls = ["Homepage", "Repository", "Issues"] if labels is None else labels
        wheel_core = self._core(name, licence, requires_python, urls, wheel_version)
        dist_info = "harness_scaffold-1.2.0.dist-info"
        with zipfile.ZipFile(folder / self.WHEEL, "w") as wheel:
            wheel.writestr(f"{dist_info}/METADATA", wheel_core)
            wheel.writestr(
                f"{dist_info}/entry_points.txt", f"[console_scripts]\nhscaffold = {script}\n" if script else ""
            )
            if wheel_licence:
                wheel.writestr(f"{dist_info}/licenses/LICENSE", "Apache License\n")
        if not build_sdist:
            return
        sdist_core = self._core(name, licence, requires_python, urls, sdist_version)
        with tarfile.open(folder / self.SDIST, "w:gz", encoding="utf-8") as sdist:
            members = {"harness_scaffold-1.2.0/PKG-INFO": sdist_core}
            if sdist_licence:
                members["harness_scaffold-1.2.0/LICENSE"] = "Apache License\n"
            for member, text in members.items():
                data = text.encode("utf-8")
                info = tarfile.TarInfo(member)
                info.size = len(data)
                sdist.addfile(info, io.BytesIO(data))

    def _headers(self, folder: Path, archive: str) -> Dict[str, List[str]]:
        headers = self._load().DistributionMetadata(folder).headers(folder / archive)
        return {header.name: header.values for header in headers}

    def _run(
        self, folder: Path, tag: Optional[str] = None, output: Optional[Path] = None
    ) -> subprocess.CompletedProcess[str]:
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["HSCAFFOLD_DIST"] = str(folder)
        if tag is not None:
            env["HSCAFFOLD_RELEASE_TAG"] = tag
        if output is not None:
            env["GITHUB_OUTPUT"] = str(output)
        return subprocess.run([sys.executable, str(self.SCRIPT)], env=env, capture_output=True, text=True, check=False)

    def test_a_good_pair_has_no_problem(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        assert self._load().DistributionMetadata(tmp_path).problems() == []

    def test_the_expected_version_matching_the_wheel_has_no_problem(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        assert self._load().DistributionMetadata(tmp_path).problems("1.2.0") == []

    @pytest.mark.parametrize(
        ("broken", "file", "sentence"),
        [
            ({"name": "other"}, "both", "{file}: Name is 'other', not 'harness-scaffold'."),
            ({"name": None}, "both", "{file}: Name is None, not 'harness-scaffold'."),
            ({"licence": "MIT"}, "both", "{file}: License-Expression is 'MIT', not 'Apache-2.0'."),
            ({"licence": None}, "both", "{file}: License-Expression is None, not 'Apache-2.0'."),
            ({"requires_python": ">=3.9"}, "both", "{file}: Requires-Python is '>=3.9', not '>=3.11'."),
            ({"requires_python": None}, "both", "{file}: Requires-Python is None, not '>=3.11'."),
            ({"labels": ["Repository", "Issues"]}, "both", "{file}: Project-URL Homepage is missing."),
            ({"labels": ["Homepage", "Issues"]}, "both", "{file}: Project-URL Repository is missing."),
            ({"labels": ["Homepage", "Repository"]}, "both", "{file}: Project-URL Issues is missing."),
            ({"wheel_licence": False}, "wheel", "{file}: the licence file LICENSE is missing."),
            ({"sdist_licence": False}, "sdist", "{file}: the licence file LICENSE is missing."),
            (
                {"script": "other.module:main"},
                "wheel",
                "{file}: the console script hscaffold is 'other.module:main', not "
                "'hscaffold.command.hscaffold:HscaffoldCommand.main'.",
            ),
            (
                {"script": None},
                "wheel",
                "{file}: the console script hscaffold is None, not "
                "'hscaffold.command.hscaffold:HscaffoldCommand.main'.",
            ),
            ({"sdist_version": "1.1.0"}, "sdist", "{file}: Version is '1.1.0', not '1.2.0'."),
        ],
    )
    def test_a_broken_field_gives_exactly_its_sentence(
        self, tmp_path: Path, broken: Dict[str, Optional[str]], file: str, sentence: str
    ) -> None:
        self._build(tmp_path, **broken)  # type: ignore[arg-type]
        files = {"wheel": [self.WHEEL], "sdist": [self.SDIST], "both": [self.WHEEL, self.SDIST]}[file]
        expected = [sentence.format(file=name) for name in files]
        assert self._load().DistributionMetadata(tmp_path).problems() == expected

    def test_an_expected_version_that_differs_from_the_wheel_is_a_problem(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        assert self._load().DistributionMetadata(tmp_path).problems("1.3.0") == [
            f"{self.WHEEL}: Version is '1.2.0', not '1.3.0'."
        ]

    def test_the_wheel_is_the_one_whl_of_the_folder(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        assert self._load().DistributionMetadata(tmp_path).wheel() == tmp_path / self.WHEEL

    def test_the_sdist_is_the_one_tar_gz_of_the_folder(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        assert self._load().DistributionMetadata(tmp_path).sdist() == tmp_path / self.SDIST

    def test_a_folder_without_a_wheel_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            self._load().DistributionMetadata(tmp_path).wheel()

    def test_a_folder_without_an_sdist_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            self._load().DistributionMetadata(tmp_path).sdist()

    def test_two_wheels_are_refused(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        (tmp_path / "harness_scaffold-1.3.0-py3-none-any.whl").write_bytes((tmp_path / self.WHEEL).read_bytes())
        with pytest.raises(ValueError, match=r"\S"):
            self._load().DistributionMetadata(tmp_path).wheel()

    def test_two_sdists_are_refused(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        (tmp_path / "harness_scaffold-1.3.0.tar.gz").write_bytes((tmp_path / self.SDIST).read_bytes())
        with pytest.raises(ValueError, match=r"\S"):
            self._load().DistributionMetadata(tmp_path).sdist()

    def test_the_headers_of_a_wheel_keep_each_value_in_file_order(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        headers = self._headers(tmp_path, self.WHEEL)
        assert headers["Name"] == ["harness-scaffold"]
        assert [value.split(",")[0] for value in headers["Project-URL"]] == ["Homepage", "Repository", "Issues"]

    def test_the_headers_give_each_name_once_in_the_order_it_first_appears(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        headers = self._load().DistributionMetadata(tmp_path).headers(tmp_path / self.WHEEL)
        assert [header.name for header in headers] == [
            "Metadata-Version",
            "Name",
            "Version",
            "License-Expression",
            "Requires-Python",
            "Project-URL",
        ]

    def test_the_headers_of_an_sdist_are_read_from_its_pkg_info(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        headers = self._headers(tmp_path, self.SDIST)
        assert headers["License-Expression"] == ["Apache-2.0"]

    def test_the_headers_of_a_zip_are_refused(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        with pytest.raises(ValueError, match=r"\S"):
            self._load().DistributionMetadata(tmp_path).headers(tmp_path / "archive.zip")

    def test_the_headers_of_a_wheel_without_metadata_are_refused(self, tmp_path: Path) -> None:
        path = tmp_path / self.WHEEL
        with zipfile.ZipFile(path, "w") as wheel:
            wheel.writestr("harness_scaffold-1.2.0.dist-info/WHEEL", "Wheel-Version: 1.0\n")
        with pytest.raises(FileNotFoundError):
            self._load().DistributionMetadata(tmp_path).headers(path)

    def test_the_scripts_are_read_from_the_wheel(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        scripts = self._load().DistributionMetadata(tmp_path).scripts()
        assert [(script.name, script.target) for script in scripts] == [("hscaffold", self.TARGET)]

    def test_the_scripts_come_in_the_order_of_the_file(self, tmp_path: Path) -> None:
        self._build(tmp_path, script="z.module:main\nalpha = a.module:main")
        scripts = self._load().DistributionMetadata(tmp_path).scripts()
        assert [(script.name, script.target) for script in scripts] == [
            ("hscaffold", "z.module:main"),
            ("alpha", "a.module:main"),
        ]

    def test_a_wheel_without_entry_points_has_no_script(self, tmp_path: Path) -> None:
        self._build(tmp_path, script=None)
        assert self._load().DistributionMetadata(tmp_path).scripts() == []

    def test_the_version_is_read_from_the_wheel(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        assert self._load().DistributionMetadata(tmp_path).version() == "1.2.0"

    def test_main_returns_zero_and_writes_the_version_for_a_good_pair(self, tmp_path: Path) -> None:
        self._build(tmp_path / "dist")
        output = tmp_path / "github-output"
        result = self._run(tmp_path / "dist", tag="v1.2.0", output=output)
        assert result.returncode == 0
        assert result.stdout == ""
        assert output.read_text(encoding="utf-8") == "version=1.2.0\n"

    def test_main_without_a_release_tag_makes_no_version_check(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        assert self._run(tmp_path, tag="").returncode == 0

    def test_main_returns_one_and_prints_the_problems_for_a_tag_that_differs(self, tmp_path: Path) -> None:
        self._build(tmp_path)
        result = self._run(tmp_path, tag="v1.3.0")
        assert result.returncode == 1
        assert result.stdout == f"{self.WHEEL}: Version is '1.2.0', not '1.3.0'.\n"

    def test_main_returns_one_and_prints_the_problems_for_a_broken_pair(self, tmp_path: Path) -> None:
        self._build(tmp_path, licence="MIT")
        result = self._run(tmp_path)
        assert result.returncode == 1
        assert result.stdout.splitlines() == [
            f"{self.WHEEL}: License-Expression is 'MIT', not 'Apache-2.0'.",
            f"{self.SDIST}: License-Expression is 'MIT', not 'Apache-2.0'.",
        ]

    def test_main_gives_the_same_output_run_twice(self, tmp_path: Path) -> None:
        self._build(tmp_path, licence="MIT")
        first = self._run(tmp_path, tag="v1.2.0")
        second = self._run(tmp_path, tag="v1.2.0")
        assert first.returncode == 1
        assert (first.returncode, first.stdout) == (second.returncode, second.stdout)
