from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from uuid import uuid4

import typer
from typer.testing import CliRunner, Result

from hscaffold.command.credential.credential import CredentialsCommand
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.credential.exception import SECredentialMissingError
from hscaffold.core.credential.store import CredentialStore
from tests.core.credential.keyring.refusing_keyring import RefusingKeyring
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestCredentialsCommand:
    def nothing(self) -> None:
        return None

    def token(self) -> str:
        return "tok-" + uuid4().hex

    def app(self, store: CredentialStore) -> typer.Typer:
        app = typer.Typer(add_completion=False)
        app.callback()(self.nothing)
        CredentialsCommand(store=store).register(app)
        return app

    def run(self, store: CredentialStore, arguments: List[str], text: Optional[str] = None) -> Result:
        return CliRunner().invoke(self.app(store), ["credentials", *arguments], input=text, env=ENVIRONMENT)

    def stand_in_store(self, environment: Optional[Dict[str, str]] = None) -> Tuple[CredentialStore, StandInKeyring]:
        keyring = StandInKeyring()
        return CredentialStore(environment=environment or {}, backend=keyring), keyring

    def test_set_stores_the_token_in_the_keyring_under_the_hscaffold_service(self) -> None:
        store, keyring = self.stand_in_store()
        token = self.token()
        result = self.run(store, ["set", "github"], token + "\n")
        assert result.exit_code == 0
        assert keyring.entries[("hscaffold", "github")] == token

    def test_set_never_echoes_the_token(self) -> None:
        store, _ = self.stand_in_store()
        token = self.token()
        result = self.run(store, ["set", "github"], token + "\n")
        assert token not in result.output

    def test_show_masks_the_token_and_names_its_source_and_variable(self) -> None:
        store, _ = self.stand_in_store()
        token = self.token()
        self.run(store, ["set", "github"], token + "\n")
        result = self.run(store, ["show", "github"])
        assert result.exit_code == 0
        assert "********" in result.output
        assert "keyring" in result.output
        assert "HSCAFFOLD_GITHUB_TOKEN" in result.output
        assert token not in result.output

    def test_show_prints_the_environment_when_the_variable_is_set(self) -> None:
        token = self.token()
        store = CredentialStore(environment={"HSCAFFOLD_GITHUB_TOKEN": token}, backend=RefusingKeyring())
        result = self.run(store, ["show", "github"])
        assert result.exit_code == 0
        assert "environment" in result.output
        assert token not in result.output

    def test_remove_twice_exits_zero_and_the_second_run_has_nothing_to_remove(self) -> None:
        store, keyring = self.stand_in_store()
        self.run(store, ["set", "github"], self.token() + "\n")
        first = self.run(store, ["remove", "github"])
        assert first.exit_code == 0
        assert ("hscaffold", "github") not in keyring.entries
        second = self.run(store, ["remove", "github"])
        assert second.exit_code == 0
        assert "nothing to remove" in second.output

    def test_an_unknown_name_is_a_usage_error(self) -> None:
        store, _ = self.stand_in_store()
        result = self.run(store, ["set", "nosuch"], self.token() + "\n")
        assert result.exit_code == 2

    def test_show_with_nothing_stored_ends_on_a_missing_credential_error(self) -> None:
        store, _ = self.stand_in_store()
        result = self.run(store, ["show", "github"])
        assert result.exit_code != 0
        assert isinstance(result.exception, SECredentialMissingError)

    def test_the_application_registers_the_credentials_group(self) -> None:
        application = HscaffoldCommand().application()
        assert "credentials" in [group.name for group in application.registered_groups]
