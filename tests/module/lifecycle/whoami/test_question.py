from __future__ import annotations

import asyncio

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import SELifecyclePersonUnknown
from hscaffold.module.lifecycle.whoami.whoami import Whoami
from tests.module.lifecycle.whoami.helpers import a_whoami, plain_lookup, stated, write_project


class TestQuestion:
    def test_the_question_is_the_one_the_specification_words(self) -> None:
        assert Whoami.QUESTION == "Who are you? Type your id in team.people."

    def test_a_terminal_is_asked_exactly_once_and_the_answer_is_recorded(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        whoami, probe = a_whoami(roots, plain_lookup(roots), answers="bob\nana\n", interactive=True)
        assert asyncio.run(whoami.whoami()) == ExitCode.SUCCESS
        assert probe.output.getvalue().count(Whoami.QUESTION) == 1
        assert "Bob Stone" in probe.output.getvalue()
        assert stated(roots) == "bob"

    def test_the_next_run_asks_nothing(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        asyncio.run(a_whoami(roots, plain_lookup(roots), answers="bob\n", interactive=True)[0].whoami())
        whoami, probe = a_whoami(roots, plain_lookup(roots), answers="ana\n", interactive=True)
        assert asyncio.run(whoami.whoami()) == ExitCode.SUCCESS
        assert Whoami.QUESTION not in probe.output.getvalue()
        assert stated(roots) == "bob"

    def test_a_handle_given_is_never_asked_for(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        whoami, probe = a_whoami(roots, plain_lookup(roots), answers="bob\n", interactive=True)
        asyncio.run(whoami.whoami("ana"))
        assert Whoami.QUESTION not in probe.output.getvalue()
        assert stated(roots) == "ana"

    def test_an_answer_is_a_handle_that_is_checked(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        whoami, _ = a_whoami(roots, plain_lookup(roots), answers="zed\n", interactive=True)
        with pytest.raises(SELifecyclePersonUnknown):
            asyncio.run(whoami.whoami())
        assert stated(roots) is None

    def test_no_answer_fails_and_names_the_next_step(self, roots: ScopeRoots) -> None:
        write_project(roots.project)
        whoami, probe = a_whoami(roots, plain_lookup(roots), answers="", interactive=True)
        assert asyncio.run(whoami.whoami()) == ExitCode.FAILURE
        assert probe.output.getvalue().count(Whoami.QUESTION) == 1
        assert "hscaffold whoami --set" in probe.output.getvalue()
        assert stated(roots) is None
