from __future__ import annotations

import io
import logging
from pathlib import Path
from typing import Dict, Iterator, List

import pytest
from keyring.backends.fail import Keyring as NoKeyring

from hscaffold.core.credential.exception import (
    SECredentialEmptyError,
    SECredentialKeyringError,
    SECredentialMissingError,
    SECredentialUnusableError,
)
from hscaffold.core.credential.store import CredentialStore
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.credential.enums import CredentialName, CredentialSource
from hscaffold.model.core.credential.token.token import CredentialToken
from tests.core.credential.keyring.refusing_keyring import RefusingKeyring
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestCredentialStore:
    TOKEN = "ghp_" + "a1" * 18
    OTHER = "ghp_" + "b2" * 18
    VARIABLE = "HSCAFFOLD_GITHUB_TOKEN"
    BROKEN = "first-part\nsecond-part"

    @pytest.fixture
    def hscaffold_logger_cleanup(self) -> Iterator[logging.Logger]:
        target = logging.getLogger("hscaffold")
        before = list(target.handlers)
        yield target
        for handler in list(target.handlers):
            if handler not in before:
                target.removeHandler(handler)

    def _tree(self, root: Path) -> List[str]:
        return sorted(str(path.relative_to(root)) for path in root.rglob("*"))

    def test_a_saved_token_is_read_back_from_the_keyring(self) -> None:
        keyring = StandInKeyring()
        store = CredentialStore(environment={}, backend=keyring)
        store.save_token(CredentialName.GITHUB, self.TOKEN)
        token = store.read_token(CredentialName.GITHUB)
        assert token.secret() == self.TOKEN
        assert token.source == CredentialSource.KEYRING
        assert token.name == CredentialName.GITHUB

    def test_the_entry_sits_under_the_hscaffold_service_and_the_credential_name(self) -> None:
        keyring = StandInKeyring()
        CredentialStore(environment={}, backend=keyring).save_token(CredentialName.GITLAB, self.TOKEN)
        assert keyring.entries == {("hscaffold", "gitlab"): self.TOKEN}

    @pytest.mark.parametrize("pasted", [f"  {TOKEN}  ", f"\n{TOKEN}\n", f"\t{TOKEN} "])
    def test_a_token_pasted_with_surrounding_spaces_is_stored_stripped(self, pasted: str) -> None:
        keyring = StandInKeyring()
        CredentialStore(environment={}, backend=keyring).save_token(CredentialName.GITHUB, pasted)
        assert keyring.entries[("hscaffold", "github")] == self.TOKEN

    def test_the_variable_wins_and_the_keyring_is_never_called(self) -> None:
        keyring = RefusingKeyring()
        store = CredentialStore(environment={self.VARIABLE: self.TOKEN}, backend=keyring)
        token = store.read_token(CredentialName.GITHUB)
        assert token.secret() == self.TOKEN
        assert token.source == CredentialSource.ENVIRONMENT
        assert keyring.calls == []

    def test_the_variable_is_read_stripped(self) -> None:
        store = CredentialStore(environment={self.VARIABLE: f" {self.TOKEN} "}, backend=RefusingKeyring())
        assert store.read_token(CredentialName.GITHUB).secret() == self.TOKEN

    def test_the_variable_wins_over_a_keyring_that_holds_another_value(self) -> None:
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "github")] = self.OTHER
        store = CredentialStore(environment={self.VARIABLE: self.TOKEN}, backend=keyring)
        token = store.read_token(CredentialName.GITHUB)
        assert token.secret() == self.TOKEN
        assert token.source == CredentialSource.ENVIRONMENT
        assert keyring.calls == []

    @pytest.mark.parametrize("blank", ["", "   ", "\t\n"])
    def test_a_blank_variable_falls_back_to_the_keyring_with_a_warning(
        self, blank: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "github")] = self.OTHER
        store = CredentialStore(environment={self.VARIABLE: blank}, backend=keyring)
        with caplog.at_level(logging.DEBUG):
            token = store.read_token(CredentialName.GITHUB)
        assert token.secret() == self.OTHER
        assert token.source == CredentialSource.KEYRING
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert any(self.VARIABLE in record.getMessage() for record in warnings)

    def test_a_missing_credential_names_the_command_and_the_variable(self) -> None:
        store = CredentialStore(environment={}, backend=StandInKeyring())
        with pytest.raises(SECredentialMissingError) as raised:
            store.read_token(CredentialName.GITHUB)
        message = str(raised.value)
        assert "github" in message
        assert "hscaffold credentials set github" in message
        assert self.VARIABLE in message

    def test_a_machine_with_no_keyring_refuses_a_read_and_names_the_way_out(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        monkeypatch.chdir(tmp_path)
        before = self._tree(tmp_path)
        store = CredentialStore(environment={}, backend=NoKeyring())
        with pytest.raises(SECredentialKeyringError) as raised:
            store.read_token(CredentialName.GITHUB)
        message = str(raised.value)
        assert "github" in message
        assert "hscaffold credentials set github" in message
        assert self.VARIABLE in message
        assert self._tree(tmp_path) == before

    def test_a_machine_with_no_keyring_refuses_a_save_and_writes_no_file(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        monkeypatch.chdir(tmp_path)
        before = self._tree(tmp_path)
        store = CredentialStore(environment={}, backend=NoKeyring())
        with pytest.raises(SECredentialKeyringError) as raised:
            store.save_token(CredentialName.GITHUB, self.TOKEN)
        message = str(raised.value)
        assert self.TOKEN not in message
        assert "github" in message
        assert "hscaffold credentials set github" in message
        assert self.VARIABLE in message
        assert self._tree(tmp_path) == before

    def _run(self, store: CredentialStore, operation: str) -> None:
        if operation == "read":
            store.read_token(CredentialName.GITHUB)
        elif operation == "save":
            store.save_token(CredentialName.GITHUB, self.TOKEN)
        else:
            store.delete_token(CredentialName.GITHUB)

    @pytest.mark.parametrize("operation", ["read", "save", "delete"])
    def test_a_failing_keyring_raises_a_keyring_error(self, operation: str) -> None:
        keyring = StandInKeyring(failing=True)
        store = CredentialStore(environment={}, backend=keyring)
        with pytest.raises(SECredentialKeyringError):
            self._run(store, operation)
        assert len(keyring.calls) == 1

    @pytest.mark.parametrize("empty", ["", "  ", "\n\t"])
    def test_an_empty_token_is_refused_before_the_keyring_is_called(self, empty: str) -> None:
        keyring = StandInKeyring()
        store = CredentialStore(environment={}, backend=keyring)
        with pytest.raises(SECredentialEmptyError) as raised:
            store.save_token(CredentialName.GITHUB, empty)
        assert raised.value.exit_code == ExitCode.USAGE
        assert keyring.calls == []

    @pytest.mark.parametrize("source", [CredentialSource.KEYRING, CredentialSource.ENVIRONMENT])
    def test_reading_a_token_with_a_line_break_is_refused_and_never_quoted(
        self, source: CredentialSource, caplog: pytest.LogCaptureFixture
    ) -> None:
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "github")] = self.BROKEN
        environment = {self.VARIABLE: self.BROKEN} if source == CredentialSource.ENVIRONMENT else {}
        store = CredentialStore(environment=environment, backend=keyring, masks=[])
        with caplog.at_level(logging.DEBUG), pytest.raises(SECredentialUnusableError) as raised:
            store.read_token(CredentialName.GITHUB)
        message = str(raised.value)
        assert raised.value.exit_code == ExitCode.USAGE
        assert source.value in message
        assert "hscaffold credentials set github" in message
        assert self.VARIABLE in message
        assert "second-part" not in message + str(raised.value.__cause__) + caplog.text

    def test_an_unusable_token_is_handled_as_a_missing_one_by_the_adapters(self) -> None:
        assert issubclass(SECredentialUnusableError, SECredentialMissingError)

    def test_saving_a_token_with_a_line_break_is_refused_before_the_keyring_is_called(self) -> None:
        keyring = StandInKeyring()
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        with pytest.raises(SECredentialUnusableError) as raised:
            store.save_token(CredentialName.GITHUB, self.BROKEN)
        assert "second-part" not in str(raised.value)
        assert keyring.calls == []

    def test_removing_a_token_twice_returns_true_then_false(self) -> None:
        keyring = StandInKeyring()
        store = CredentialStore(environment={}, backend=keyring)
        store.save_token(CredentialName.GITHUB, self.TOKEN)
        assert store.delete_token(CredentialName.GITHUB) is True
        assert store.delete_token(CredentialName.GITHUB) is False
        assert keyring.entries == {}

    def test_removing_a_token_leaves_the_variable_alone(self) -> None:
        environment = {self.VARIABLE: self.TOKEN}
        keyring = StandInKeyring()
        keyring.entries[("hscaffold", "github")] = self.OTHER
        store = CredentialStore(environment=environment, backend=keyring)
        assert store.delete_token(CredentialName.GITHUB) is True
        assert environment == {self.VARIABLE: self.TOKEN}

    @pytest.mark.parametrize("source", [CredentialSource.KEYRING, CredentialSource.ENVIRONMENT])
    def test_a_token_that_is_read_is_registered_with_the_masks(self, source: CredentialSource) -> None:
        mask = SecretMask()
        keyring = StandInKeyring()
        environment: Dict[str, str] = {}
        if source == CredentialSource.ENVIRONMENT:
            environment[self.VARIABLE] = self.TOKEN
        else:
            keyring.entries[("hscaffold", "github")] = self.TOKEN
        store = CredentialStore(environment=environment, backend=keyring, masks=[mask])
        token = store.read_token(CredentialName.GITHUB)
        assert token.source == source
        assert self.TOKEN not in mask.mask(f"Authorization: token {self.TOKEN}")

    def test_a_token_that_is_saved_is_registered_with_the_masks(self) -> None:
        mask = SecretMask()
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=[mask])
        store.save_token(CredentialName.GITHUB, f" {self.TOKEN} ")
        assert self.TOKEN not in mask.mask(f"pushed with {self.TOKEN}")

    def test_a_store_with_no_masks_finds_the_filters_of_the_hscaffold_handlers(
        self, hscaffold_logger_cleanup: logging.Logger
    ) -> None:
        mask = SecretMask()
        handler = logging.StreamHandler()
        handler.addFilter(mask)
        store = CredentialStore(environment={}, backend=StandInKeyring(), masks=None)
        hscaffold_logger_cleanup.addHandler(handler)
        store.save_token(CredentialName.GITHUB, self.TOKEN)
        assert self.TOKEN not in mask.mask(f"leak {self.TOKEN}")

    @pytest.mark.parametrize("source", [CredentialSource.KEYRING, CredentialSource.ENVIRONMENT])
    def test_no_log_record_holds_the_token(self, source: CredentialSource, caplog: pytest.LogCaptureFixture) -> None:
        keyring = StandInKeyring()
        environment = {self.VARIABLE: self.TOKEN} if source == CredentialSource.ENVIRONMENT else {}
        store = CredentialStore(environment=environment, backend=keyring)
        with caplog.at_level(logging.DEBUG):
            store.save_token(CredentialName.GITHUB, self.TOKEN)
            store.read_token(CredentialName.GITHUB)
            store.delete_token(CredentialName.GITHUB)
            store.delete_token(CredentialName.GITHUB)
        assert caplog.records
        assert all(self.TOKEN not in record.getMessage() for record in caplog.records)
        assert all(self.TOKEN not in (record.exc_text or "") for record in caplog.records)

    @pytest.fixture
    def output(self) -> io.StringIO:
        return io.StringIO()

    @pytest.fixture
    def console(self, output: io.StringIO) -> TerminalConsole:
        return TerminalConsole(probe=ModeProbe(environment={}, stdout=output, plain=True))

    @pytest.fixture
    def keyring(self) -> StandInKeyring:
        return StandInKeyring()

    @pytest.fixture
    def store(self, keyring: StandInKeyring, console: TerminalConsole) -> CredentialStore:
        return CredentialStore(environment={}, backend=keyring, masks=[], console=console)

    def test_setting_a_token_stores_it_in_the_keyring_under_the_service(
        self, store: CredentialStore, keyring: StandInKeyring, output: io.StringIO
    ) -> None:
        store.set_token(CredentialName.GITHUB, self.TOKEN)
        assert keyring.entries[("hscaffold", "github")] == self.TOKEN
        text = output.getvalue()
        assert CredentialStore.STORED.format(name="github") in text
        assert self.TOKEN not in text

    def test_showing_a_stored_token_prints_the_mask_the_source_and_the_variable(
        self, store: CredentialStore, output: io.StringIO
    ) -> None:
        store.set_token(CredentialName.GITHUB, self.TOKEN)
        output.truncate(0)
        output.seek(0)
        store.show_token(CredentialName.GITHUB)
        text = output.getvalue()
        assert CredentialToken.MASK in text
        assert "keyring" in text
        assert self.VARIABLE in text
        assert self.TOKEN not in text

    def test_showing_a_token_from_the_environment_never_calls_the_keyring(self, output: io.StringIO) -> None:
        keyring = RefusingKeyring()
        console = TerminalConsole(probe=ModeProbe(environment={}, stdout=output, plain=True))
        CredentialStore(environment={self.VARIABLE: self.TOKEN}, backend=keyring, masks=[], console=console).show_token(
            CredentialName.GITHUB
        )
        text = output.getvalue()
        assert "environment" in text
        assert CredentialToken.MASK in text
        assert self.TOKEN not in text
        assert keyring.calls == []

    def test_removing_a_token_twice_reports_it_then_does_nothing(
        self, store: CredentialStore, keyring: StandInKeyring, output: io.StringIO
    ) -> None:
        store.set_token(CredentialName.GITHUB, self.TOKEN)
        store.remove_token(CredentialName.GITHUB)
        assert CredentialStore.REMOVED.format(name="github") in output.getvalue()
        assert ("hscaffold", "github") not in keyring.entries
        store.remove_token(CredentialName.GITHUB)
        assert CredentialStore.NOTHING_TO_REMOVE.format(name="github") in output.getvalue()

    def test_showing_a_credential_that_is_nowhere_raises_the_missing_error(self, store: CredentialStore) -> None:
        with pytest.raises(SECredentialMissingError):
            store.show_token(CredentialName.GITLAB)

    @pytest.mark.parametrize("token", ["", "   ", "\t\n"])
    def test_setting_an_empty_token_raises_the_empty_error(
        self, store: CredentialStore, keyring: StandInKeyring, token: str
    ) -> None:
        with pytest.raises(SECredentialEmptyError):
            store.set_token(CredentialName.GITHUB, token)
        assert keyring.entries == {}

    def test_no_log_record_holds_the_token_at_debug(
        self, store: CredentialStore, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            store.set_token(CredentialName.GITHUB, self.TOKEN)
            store.show_token(CredentialName.GITHUB)
            store.remove_token(CredentialName.GITHUB)
        assert caplog.records
        assert all(self.TOKEN not in record.getMessage() for record in caplog.records)
        assert self.TOKEN not in caplog.text
