from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.company.exception import SECompanyNotExtendedError
from hscaffold.module.lifecycle.company.pin.pin import CompanyPins
from hscaffold.module.lifecycle.company.update.update import CompanyUpdate
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.company.helpers import (
    NAME,
    UNFIT_RANGE,
    a_console,
    a_project,
    a_rule_pack,
    checkouts,
    contents,
    engine_source,
    extending_project,
    lock_of,
    publish,
    versions_of,
)
from tests.module.lifecycle.tty import TtyProbe

FIRST_SETTINGS = "board:\n  close-done: false\nrelease:\n  artefacts-dir: dist\n"
NEXT_SETTINGS = "board:\n  close-done: true\nrelease:\n  artefacts-dir: out\n"
FIRST_OVERRIDES = {"CLAUDE.md": "one\n", ".claude/rules/kept.md": "kept\n", ".claude/rules/removed.md": "gone\n"}
NEXT_OVERRIDES = {"CLAUDE.md": "two\n", ".claude/rules/kept.md": "kept\n", ".claude/rules/added.md": "new\n"}
OWN_KEY = "board:\n  close-done: false\n"


class TestCompanyUpdate:
    def _company(self, local_source: Callable[[str], LocalSource]) -> LocalSource:
        return publish(local_source("company"), "1.0.0", FIRST_SETTINGS, FIRST_OVERRIDES)

    def _newer(self, company: LocalSource, lock: str = "") -> None:
        publish(company, "1.1.0", NEXT_SETTINGS, NEXT_OVERRIDES, lock or None)

    def _update(self, root: Path, answers: str = "", interactive: bool = True) -> Tuple[CompanyUpdate, TtyProbe]:
        console, probe = a_console(answers, interactive)
        source = engine_source(root)
        return CompanyUpdate(root, console, source=source, pins=CompanyPins(root, source=source)), probe

    def _extends(self, root: Path) -> str:
        data = HarnessConfigFile().read_data(root / "harness.yaml")
        assert isinstance(data, dict)
        return str(data["extends"])

    def _shown(self, probe: TtyProbe, capsys: pytest.CaptureFixture[str]) -> str:
        captured = capsys.readouterr()
        return " ".join(f"{probe.output.getvalue()} {captured.out} {captured.err}".split())

    @pytest.mark.parametrize("unfit", [False, True])
    def test_a_project_with_no_newer_fitting_tag_is_up_to_date(
        self, local_source: Callable[[str], LocalSource], root: Path, unfit: bool
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        if unfit:
            publish(company, "2.0.0", engine=UNFIT_RANGE)
        update, _ = self._update(root)
        assert run(update.newer()) is None
        assert checkouts(root) == []

    def test_the_newest_fitting_signed_tag_is_offered(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        self._newer(company)
        publish(company, "2.0.0", engine=UNFIT_RANGE)
        update, _ = self._update(root)
        preview = run(update.newer())
        assert preview is not None
        assert (preview.pin.kind, preview.pin.version) == (PackKind.COMPANY, "1.1.0")

    def test_the_changes_list_the_resolved_keys_and_the_override_files_that_differ(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company, extra=OWN_KEY)
        self._newer(company)
        update, _ = self._update(root)
        preview = run(update.newer())
        assert preview is not None
        change = update.changes(preview)
        assert (change.source, change.current, change.offered) == (company.url, "1.0.0", "1.1.0")
        assert "release.artefacts-dir" in change.keys
        assert "board.close-done" not in change.keys
        assert change.files == [".claude/rules/added.md", ".claude/rules/removed.md", "CLAUDE.md"]

    def test_a_project_that_extends_nothing_has_no_newer_version_to_look_for(self, root: Path) -> None:
        a_project(root)
        update, _ = self._update(root)
        with pytest.raises(SECompanyNotExtendedError):
            run(update.newer())

    def test_updating_a_project_that_extends_nothing_fails_and_says_so(
        self, root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        a_project(root)
        before = contents(root)
        update, probe = self._update(root, "y\n")
        assert run(update.update()) in (ExitCode.FAILURE, ExitCode.USAGE)
        assert "extends" in self._shown(probe, capsys)
        assert contents(root) == before

    @pytest.mark.parametrize(("answers", "interactive"), [("", False), ("n\n", True)])
    def test_nothing_is_written_without_a_confirmation(
        self,
        local_source: Callable[[str], LocalSource],
        root: Path,
        capsys: pytest.CaptureFixture[str],
        answers: str,
        interactive: bool,
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        self._newer(company)
        before = contents(root)
        update, probe = self._update(root, answers, interactive)
        assert run(update.update()) == ExitCode.CANCELLED
        assert contents(root) == before
        assert checkouts(root) == []
        shown = self._shown(probe, capsys)
        assert "release.artefacts-dir" in shown
        assert ".claude/rules/added.md" in shown

    def test_a_confirmed_update_pins_the_new_version_and_keeps_the_old_one(
        self, local_source: Callable[[str], LocalSource], root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        self._newer(company)
        update, probe = self._update(root, "y\n")
        assert run(update.update()) == ExitCode.SUCCESS
        pin = engine_source(root).pinned()[0]
        assert (pin.version, pin.previous) == ("1.1.0", "1.0.0")
        assert self._extends(root) == f"{company.url}@1.1.0"
        config = HarnessConfigFile().load(root / "harness.yaml")
        assert config.release is not None
        assert config.release.artefacts_dir == "out"
        shown = self._shown(probe, capsys)
        assert "pull request" in shown
        assert "harness.yaml" in shown
        assert "hscaffold.lock" in shown
        assert ".hscaffold" in shown

    def test_a_confirmed_update_installs_the_new_company_pins(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, root: Path
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        demo = a_rule_pack(local_source, "demo")
        self._newer(company, lock_of(tmp_path / "scratch", [(PackKind.RULE, demo)]))
        update, _ = self._update(root, "y\n")
        assert run(update.update()) == ExitCode.SUCCESS
        assert versions_of(root) == {NAME: "1.1.0", "demo": "1.0.0"}

    def test_updating_a_project_that_is_up_to_date_writes_nothing(
        self, local_source: Callable[[str], LocalSource], root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        before = contents(root)
        update, probe = self._update(root, "y\n")
        assert run(update.update()) == ExitCode.SUCCESS
        assert "up to date" in self._shown(probe, capsys)
        assert contents(root) == before

    def test_a_rollback_goes_back_to_the_previous_pin(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        self._newer(company)
        first, _ = self._update(root, "y\n")
        assert run(first.update()) == ExitCode.SUCCESS
        second, _ = self._update(root, "y\n")
        assert run(second.update(rollback=True)) == ExitCode.SUCCESS
        assert versions_of(root) == {NAME: "1.0.0"}
        assert self._extends(root) == f"{company.url}@1.0.0"

    def test_a_rollback_with_no_previous_pin_fails_and_writes_nothing(
        self, local_source: Callable[[str], LocalSource], root: Path
    ) -> None:
        company = self._company(local_source)
        extending_project(root, company)
        before = contents(root)
        update, _ = self._update(root, "y\n")
        assert run(update.update(rollback=True)) in (ExitCode.FAILURE, ExitCode.USAGE)
        assert contents(root) == before
