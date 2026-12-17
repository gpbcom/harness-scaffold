from __future__ import annotations

import tomllib
from importlib.metadata import version
from logging import Logger, getLogger
from pathlib import Path

from hscaffold.core.terminal.version.version import PackageVersion


class TestPackageVersion:
    ROOT = Path(__file__).resolve().parents[4]

    def test_the_distribution_is_harness_scaffold(self) -> None:
        assert PackageVersion.DISTRIBUTION == "harness-scaffold"

    def test_the_version_read_is_the_installed_one(self) -> None:
        assert PackageVersion().read() == version("harness-scaffold")

    def test_the_version_read_is_the_one_of_the_root_pyproject(self) -> None:
        text = (self.ROOT / "pyproject.toml").read_text(encoding="utf-8")
        declared = tomllib.loads(text)["project"]["version"]
        assert PackageVersion().read() == declared

    def test_two_reads_return_the_same_string(self) -> None:
        reader = PackageVersion()
        assert reader.read() == reader.read()

    def test_a_logger_given_to_the_constructor_is_the_one_stored(self) -> None:
        logger = getLogger("a-given-logger")
        assert PackageVersion(logger).logger is logger

    def test_without_a_logger_a_default_one_is_stored(self) -> None:
        assert isinstance(PackageVersion().logger, Logger)
