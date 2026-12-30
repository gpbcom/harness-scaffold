from __future__ import annotations

from typing import Callable

from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.extension.registry.capture.stand_in_driver import StandInDriver
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestInstall:
    def test_a_driver_package_installed_beside_the_engine_is_found_by_the_next_registry(
        self, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        assert "stand-in" not in Registry().names(RegistryKind.CAPTURE)
        target = "tests.extension.registry.capture.stand_in_driver:StandInDriver"

        install_package("acme-capture").declare("hscaffold.captures", "stand-in", target).install()

        registry = Registry()
        assert "stand-in" in registry.names(RegistryKind.CAPTURE)
        assert registry.get(RegistryKind.CAPTURE, "stand-in") is StandInDriver
