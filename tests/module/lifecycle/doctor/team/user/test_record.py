from __future__ import annotations

import asyncio
import logging
import os
import sys
from pathlib import Path

import pytest

from tests.module.lifecycle.doctor.team.helpers import ACCOUNTS, a_check, a_login
from tests.module.lifecycle.doctor.team.people_host import PeopleHost


class TestTeamUserRecord:
    def test_the_matched_person_is_recorded_as_team_me_once(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        asyncio.run(check.checks())
        assert check.person is not None
        assert check.person.id == "ana"
        assert check.record() is True
        assert settings.read().team.me == "ana"
        assert check.record() is False
        assert settings.read().team.me == "ana"

    def test_nothing_is_recorded_before_the_checks_resolved_a_person(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        assert check.person is None
        assert check.record() is False
        assert settings.read().team.me is None

    def test_a_team_me_already_set_is_kept(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        settings.record_me("ben")
        asyncio.run(check.checks())
        assert check.record() is False
        assert settings.read().team.me == "ben"

    def test_nothing_is_recorded_when_no_person_matched(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("stranger")))
        asyncio.run(check.checks())
        assert check.person is None
        assert check.record() is False
        assert settings.read().team.me is None

    @pytest.mark.skipif(
        sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
        reason="needs a non-root POSIX user",
    )
    def test_a_file_that_cannot_be_written_gives_false_and_a_warning_and_no_error(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        asyncio.run(check.checks())
        folder = settings.path().parent
        folder.mkdir(parents=True, exist_ok=True)
        folder.chmod(0o500)
        try:
            with caplog.at_level(logging.WARNING):
                assert check.record() is False
        finally:
            folder.chmod(0o700)
        assert [record for record in caplog.records if record.levelno == logging.WARNING]
