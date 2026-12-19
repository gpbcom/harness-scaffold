from __future__ import annotations

# Standard library imports
import logging
import sys
from pathlib import Path
from typing import Callable, ClassVar, Dict, Iterator, List, Optional, Tuple, Type, cast

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.module.adoption.scan.plugin.plugin import PluginRoll
from tests.extension.registry.throw_away_package import ThrowAwayPackage

GOOD_SOURCE = 'class Pack:\n    INTERFACE_VERSION = "1"\n\n    def __call__(self) -> str:\n        return "ok"\n'
CONSTRUCTOR_SOURCE = (
    'class Pack:\n    INTERFACE_VERSION = "1"\n\n    def __init__(self) -> None:\n'
    '        raise RuntimeError("cannot build")\n'
)
IMPORT_SOURCE = 'raise RuntimeError("cannot import")\n'
KIND = RegistryKind.LANGUAGE_PACK


class TestPluginRoll:
    TOKEN: ClassVar[str] = "ghp_" + "a1" * 18

    @pytest.fixture
    def site(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
        monkeypatch.syspath_prepend(str(tmp_path))
        yield tmp_path
        root = str(tmp_path.resolve())
        for name, module in list(sys.modules.items()):
            file = getattr(module, "__file__", None)
            if file and str(Path(file).resolve()).startswith(root):
                del sys.modules[name]

    @pytest.fixture
    def install_package(self, site: Path) -> Callable[[str], ThrowAwayPackage]:
        return lambda package: ThrowAwayPackage(site, package)

    def _install(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage], names: Dict[str, str]
    ) -> Registry:
        for name, source in names.items():
            module = f"{site.name}_{name}"
            install_package(f"roll-{name}").module(module, source).declare(KIND.group, name, f"{module}:Pack").install()
        return Registry(paths=[str(site)])

    def _roll(self, registry: Registry) -> PluginRoll[Callable[[], str]]:
        return PluginRoll(
            registry, KIND, ScanPart.LANGUAGE, lambda name, plugin: cast(Callable[[], Callable[[], str]], plugin)()
        )

    def _answer(self, name: str, plugin: Callable[[], str]) -> str:
        return f"{name}:{plugin()}"

    def test_an_installed_third_party_plugin_is_asked_with_no_change_to_the_engine(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        registry = self._install(site, install_package, {"cobol": GOOD_SOURCE})
        roll = self._roll(registry)

        assert roll.ask(self._answer) == [("cobol", "cobol:ok")]
        assert roll.gaps == []

    def test_the_plugins_are_asked_in_the_order_of_the_registry(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        registry = self._install(site, install_package, {"pascal": GOOD_SOURCE, "cobol": GOOD_SOURCE})
        answers = self._roll(registry).ask(self._answer)

        assert [name for name, _ in answers] == registry.names(KIND)

    @pytest.mark.parametrize(
        ("source", "reason"),
        [(IMPORT_SOURCE, None), (CONSTRUCTOR_SOURCE, "RuntimeError")],
        ids=["import", "construction"],
    )
    def test_a_plugin_that_fails_gives_one_gap_and_the_others_are_still_asked(
        self,
        site: Path,
        install_package: Callable[[str], ThrowAwayPackage],
        source: str,
        reason: Optional[str],
    ) -> None:
        registry = self._install(site, install_package, {"aaa": source, "zzz": GOOD_SOURCE})
        roll = self._roll(registry)

        answers = roll.ask(self._answer)

        assert answers == [("zzz", "zzz:ok")]
        assert len(roll.gaps) == 1
        gap = roll.gaps[0]
        assert gap.kind == GapKind.NOT_SCANNED
        assert gap.part == ScanPart.LANGUAGE
        assert gap.subject == "aaa"
        assert gap.reason
        if reason is not None:
            assert gap.reason == reason

    def test_a_plugin_that_fails_on_the_question_gives_one_gap_with_its_error_type(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        registry = self._install(site, install_package, {"aaa": GOOD_SOURCE, "zzz": GOOD_SOURCE})
        roll = self._roll(registry)

        def question(name: str, plugin: Callable[[], str]) -> str:
            if name == "aaa":
                raise ValueError("bad answer")
            return name

        assert roll.ask(question) == [("zzz", "zzz")]
        assert [(gap.subject, gap.reason) for gap in roll.gaps] == [("aaa", "ValueError")]

    def test_an_engine_exception_gives_its_cause_as_reason(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        registry = self._install(site, install_package, {"aaa": GOOD_SOURCE})
        roll = self._roll(registry)

        def question(name: str, plugin: Callable[[], str]) -> str:
            raise SEError("The manifest cannot be read.", "Fix it.")

        assert roll.ask(question) == []
        assert [gap.reason for gap in roll.gaps] == ["The manifest cannot be read."]

    def test_a_plugin_that_failed_once_is_not_asked_again(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        registry = self._install(site, install_package, {"aaa": GOOD_SOURCE, "zzz": GOOD_SOURCE})
        roll = self._roll(registry)
        asked: List[str] = []

        def question(name: str, plugin: Callable[[], str]) -> str:
            asked.append(name)
            if name == "aaa":
                raise ValueError("bad answer")
            return name

        roll.ask(question)
        second = roll.ask(question)

        assert asked == ["aaa", "zzz", "zzz"]
        assert second == [("zzz", "zzz")]
        assert len(roll.gaps) == 1

    def test_two_packages_declaring_one_name_give_a_gap_and_no_crash(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        for package in ("roll-one", "roll-two"):
            module = f"{site.name}_{package.replace('-', '_')}"
            install_package(package).module(module, GOOD_SOURCE).declare(KIND.group, "twin", f"{module}:Pack").install()
        roll = self._roll(Registry(paths=[str(site)]))

        assert roll.ask(self._answer) == []
        assert len(roll.gaps) == 1
        gap = roll.gaps[0]
        assert gap.kind == GapKind.NOT_SCANNED
        assert gap.part == ScanPart.LANGUAGE
        assert gap.subject == KIND.value
        assert "twin" in gap.reason

    def test_a_plain_exception_gives_its_type_name_only(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        registry = self._install(site, install_package, {"aaa": GOOD_SOURCE})
        roll = self._roll(registry)

        def question(name: str, plugin: Callable[[], str]) -> str:
            raise KeyError("private detail")

        roll.ask(question)

        assert [gap.reason for gap in roll.gaps] == ["KeyError"]

    @pytest.mark.parametrize("error_class", [SEError, ValueError])
    def test_a_cause_that_holds_a_token_gives_its_type_name_only(
        self,
        site: Path,
        install_package: Callable[[str], ThrowAwayPackage],
        caplog: pytest.LogCaptureFixture,
        error_class: Type[Exception],
    ) -> None:
        registry = self._install(site, install_package, {"aaa": GOOD_SOURCE})
        roll = self._roll(registry)
        token = self.TOKEN

        def question(name: str, plugin: Callable[[], str]) -> str:
            if issubclass(error_class, SEError):
                raise error_class(f"The header holds {token}.", "Rotate it.")
            raise error_class(f"The header holds {token}.")

        with caplog.at_level(logging.DEBUG):
            roll.ask(question)

        assert [gap.reason for gap in roll.gaps] == [error_class.__name__]
        assert token not in repr(roll.gaps)
        assert token not in caplog.text
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_keyboard_interrupt_is_never_caught(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        registry = self._install(site, install_package, {"aaa": GOOD_SOURCE})
        roll = self._roll(registry)

        def question(name: str, plugin: Callable[[], str]) -> Tuple[str, str]:
            raise KeyboardInterrupt

        with pytest.raises(KeyboardInterrupt):
            roll.ask(question)
