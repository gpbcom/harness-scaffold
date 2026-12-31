from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.company.choice.choice import CompanyChoice
from hscaffold.module.lifecycle.company.pin.pin import CompanyPins
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.company.helpers import (
    LICENCE,
    NAME,
    UNFIT_RANGE,
    a_console,
    a_rule_pack,
    checkouts,
    contents,
    engine_source,
    lock_of,
    publish,
    versions_of,
)
from tests.module.lifecycle.tty import TtyProbe


class TestCompanyChoice:
    def _choice(self, root: Path, answers: str = "", interactive: bool = True) -> Tuple[CompanyChoice, TtyProbe]:
        console, probe = a_console(answers, interactive)
        source = engine_source(root)
        return CompanyChoice(root, console, source=source, pins=CompanyPins(root, source=source)), probe

    def _assert_nothing_installed(self, root: Path) -> None:
        assert contents(root) == {}
        assert checkouts(root) == []
        assert not PackStore(root).holds(PackKind.COMPANY, NAME)

    def test_without_a_terminal_nothing_is_chosen_and_nothing_is_written(self, root: Path) -> None:
        choice, _ = self._choice(root, interactive=False)
        assert run(choice.choose()) is None
        assert list(root.iterdir()) == []

    def test_answering_no_chooses_nothing(self, root: Path) -> None:
        choice, probe = self._choice(root, "n\n")
        assert run(choice.choose()) is None
        assert CompanyChoice.QUESTION in probe.output.getvalue()
        assert list(root.iterdir()) == []

    def test_a_confirmed_url_installs_the_newest_fitting_signed_tag(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        company = publish(local_source("company"), "1.0.0")
        publish(company, "1.1.0")
        publish(company, "2.0.0", engine=UNFIT_RANGE)
        choice, probe = self._choice(root, f"y\n{company.url}\ny\n")
        pin = run(choice.choose())
        assert pin is not None
        assert (pin.kind, pin.name, pin.version) == (PackKind.COMPANY, NAME, "1.1.0")
        assert engine_source(root).pinned() == [pin]
        assert PackStore(root).holds(PackKind.COMPANY, NAME)
        assert choice.extends(pin) == f"{company.url}@1.1.0"
        shown = probe.output.getvalue()
        assert CompanyChoice.URL_PROMPT in shown
        assert "1.1.0" in shown
        assert LICENCE in shown
        assert "file" in shown.lower()

    def test_the_company_pins_are_installed_with_the_configuration(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, root: Path
    ) -> None:
        demo = a_rule_pack(local_source, "demo")
        lock = lock_of(tmp_path / "scratch", [(PackKind.RULE, demo)])
        company = publish(local_source("company"), "1.0.0", lock=lock)
        choice, _ = self._choice(root, f"y\n{company.url}\ny\n")
        assert run(choice.choose()) is not None
        assert versions_of(root) == {NAME: "1.0.0", "demo": "1.0.0"}

    def test_a_declined_preview_is_discarded_and_nothing_is_written(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        company = publish(local_source("company"), "1.0.0")
        choice, _ = self._choice(root, f"y\n{company.url}\nn\n")
        assert run(choice.choose()) is None
        self._assert_nothing_installed(root)

    @pytest.mark.parametrize("problem", ["untrusted-signature", "no-repository"])
    def test_a_refused_source_gives_a_warning_and_nothing(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, root: Path, problem: str
    ) -> None:
        if problem == "untrusted-signature":
            url = publish(local_source("company"), "1.0.0", signing=LocalSource.UNTRUSTED).url
        else:
            url = (tmp_path / "nowhere").as_uri()
        choice, probe = self._choice(root, f"y\n{url}\ny\n")
        assert run(choice.choose()) is None
        assert "warning" in probe.output.getvalue().lower()
        self._assert_nothing_installed(root)

    def test_undo_removes_the_pin_and_its_folder(self, local_source: Callable[[str], LocalSource], root: Path) -> None:
        company = publish(local_source("company"), "1.0.0")
        choice, _ = self._choice(root, f"y\n{company.url}\ny\n")
        pin = run(choice.choose())
        assert pin is not None
        choice.undo(pin)
        assert engine_source(root).pinned() == []
        assert not PackStore(root).holds(PackKind.COMPANY, NAME)
