from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Union

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind

GIT_NAME = "Mallory Gitconfig"
GIT_EMAIL = "mallory@gitconfig.example"
ANA = GitAccount(login="ana-martin", display_name="Ana Martin", kind=GitAccountKind.PERSON)


class TestPlainAccount:
    @pytest.fixture
    def clone(self, tmp_path: Path) -> Path:
        root = tmp_path / "clone"
        root.mkdir()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.name", GIT_NAME], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.email", GIT_EMAIL], check=True)
        return root

    @pytest.fixture
    def settings(self, tmp_path: Path) -> PersonalSettingsFile:
        return PersonalSettingsFile(home=tmp_path / "home", environment={}, platform="linux")

    @pytest.fixture
    def people(self) -> List[Dict[str, JsonValue]]:
        return [
            {"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["lead"]},
            {"id": "bob", "name": "Bob Stone", "git-account": "bob-stone", "roles": ["developer"], "active": False},
        ]

    def write_harness(self, root: Path, people: List[Dict[str, JsonValue]]) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["fake"],
            "git": {"host": "plain"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "team": {
                "roles": [{"name": "lead"}, {"name": "developer"}],
                "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
                "people": list(people),
            },
        }
        (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def adapter(self, root: Path, settings: PersonalSettingsFile) -> PlainGitAdapter:
        return PlainGitAdapter(GitConfig.model_validate({"host": "plain"}), root=root, settings=settings)

    def check_no_git_identity(self, answer: Union[GitAccount, Degradation]) -> None:
        text = repr(answer)
        assert GIT_NAME not in text
        assert GIT_EMAIL not in text

    def test_until_a_handle_is_stated_the_answer_is_an_off_degradation_naming_whoami(
        self, clone: Path, settings: PersonalSettingsFile, people: List[Dict[str, JsonValue]]
    ) -> None:
        self.write_harness(clone, people)

        answer = asyncio.run(self.adapter(clone, settings).current_account())

        assert isinstance(answer, Degradation)
        assert answer.off is True
        assert answer.operation == "current_account"
        assert "hscaffold whoami --set" in answer.instead
        self.check_no_git_identity(answer)

    def test_once_the_personal_settings_hold_team_me_the_answer_is_the_person(
        self, clone: Path, settings: PersonalSettingsFile, people: List[Dict[str, JsonValue]]
    ) -> None:
        self.write_harness(clone, people)
        settings.record_me("ana")

        answer = asyncio.run(self.adapter(clone, settings).current_account())

        assert answer == ANA
        self.check_no_git_identity(answer)

    def test_the_account_is_read_from_the_settings_at_each_call(
        self, clone: Path, settings: PersonalSettingsFile, people: List[Dict[str, JsonValue]]
    ) -> None:
        self.write_harness(clone, people)
        adapter = self.adapter(clone, settings)
        before = asyncio.run(adapter.current_account())
        settings.record_me("ana")

        assert isinstance(before, Degradation)
        assert asyncio.run(adapter.current_account()) == ANA

    @pytest.mark.parametrize("person", ["nobody", "bob"])
    def test_an_unknown_id_or_a_person_who_left_gives_the_degradation(
        self, clone: Path, settings: PersonalSettingsFile, people: List[Dict[str, JsonValue]], person: str
    ) -> None:
        self.write_harness(clone, people)
        settings.record_me(person)

        answer = asyncio.run(self.adapter(clone, settings).current_account())

        assert isinstance(answer, Degradation)
        assert answer.off is True
        assert "hscaffold whoami --set" in answer.instead
        self.check_no_git_identity(answer)

    @pytest.mark.parametrize("content", [None, "project: [unclosed", "project:\n  name: demo\n"])
    def test_a_missing_or_invalid_harness_yaml_gives_the_degradation(
        self, clone: Path, settings: PersonalSettingsFile, content: Optional[str]
    ) -> None:
        if content is not None:
            (clone / "harness.yaml").write_text(content, encoding="utf-8")
        settings.record_me("ana")

        answer = asyncio.run(self.adapter(clone, settings).current_account())

        assert isinstance(answer, Degradation)
        assert answer.off is True
        self.check_no_git_identity(answer)

    def test_unreadable_settings_give_the_degradation_and_a_warning(
        self,
        clone: Path,
        settings: PersonalSettingsFile,
        people: List[Dict[str, JsonValue]],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        self.write_harness(clone, people)
        settings.path().parent.mkdir(parents=True, exist_ok=True)
        settings.path().write_text("team: [unclosed", encoding="utf-8")

        answer = asyncio.run(self.adapter(clone, settings).current_account())

        assert isinstance(answer, Degradation)
        assert answer.off is True
        assert any(record.levelname == "WARNING" for record in caplog.records)
        self.check_no_git_identity(answer)

    def test_the_account_is_found_on_the_adapters_account_reader(
        self, clone: Path, settings: PersonalSettingsFile, people: List[Dict[str, JsonValue]]
    ) -> None:
        self.write_harness(clone, people)
        settings.record_me("ana")

        assert self.adapter(clone, settings).account.read() == ANA
