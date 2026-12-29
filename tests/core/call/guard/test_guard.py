from __future__ import annotations

# Standard library imports
import asyncio
import re
from pathlib import Path
from typing import ClassVar, List, Type, Union

# Third-party imports
import pytest
from mypy import api

# First-party imports
from hscaffold.core.call.exception import SECallPolicyInvalid
from hscaffold.core.call.guard.blocking.guard import SyncCallGuard
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.call.guard.guard import CallGuard
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.exception import SEException
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.core.call.policy.policy import RetryPolicy


class TestCallGuard:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    SNIPPET: ClassVar[str] = """\
from __future__ import annotations

from hscaffold.core.call.guard.blocking.guard import SyncCallGuard
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.git.exception import SEGitError


class Sample:
    @SyncCallGuard(SEGitError)
    def add(self, left: int, right: int) -> int:
        return left + right

    @AsyncCallGuard(SEGitError)
    async def fetch(self, name: str) -> str:
        return name


async def use(sample: Sample) -> None:
    reveal_type(sample.add)
    reveal_type(sample.fetch)
    reveal_type(sample.add(1, 2))
    reveal_type(await sample.fetch("a"))
    sample.add("a", 1)
    await sample.fetch(1)
"""

    def test_mypy_keeps_the_parameters_and_the_result_of_the_decorated_methods(self, tmp_path: Path) -> None:
        snippet = tmp_path / "snippet.py"
        snippet.write_text(self.SNIPPET, encoding="utf-8")
        lines = self.SNIPPET.splitlines()
        wrong_add = lines.index('    sample.add("a", 1)') + 1
        wrong_fetch = lines.index("    await sample.fetch(1)") + 1

        report, failure, status = api.run(
            [
                "--config-file",
                str(self.ROOT / "pyproject.toml"),
                "--no-incremental",
                "--cache-dir",
                str(tmp_path / "cache"),
                str(snippet),
            ]
        )

        # Older releases of mypy write the builtin types with their module, newer ones without it.
        output = report.replace("builtins.", "")
        revealed: List[str] = re.findall(r'Revealed type is "(.*)"', output)
        errors = [line for line in output.splitlines() if ": error:" in line]
        assert failure == ""
        assert status == 1
        assert revealed == [
            "def (left: int, right: int) -> int",
            "def (name: str) -> typing.Coroutine[None, None, str]",
            "int",
            "str",
        ]
        assert len(errors) == 2, output
        assert f"snippet.py:{wrong_add}: error:" in errors[0]
        assert f"snippet.py:{wrong_fetch}: error:" in errors[1]
        assert all(line.endswith("[arg-type]") for line in errors)

    @pytest.mark.parametrize(
        ("form", "module"),
        [
            (SyncCallGuard, "hscaffold.core.call.guard.blocking.guard"),
            (AsyncCallGuard, "hscaffold.core.call.guard.coroutine.guard"),
        ],
    )
    def test_each_form_is_a_call_guard_in_its_own_module(self, form: Type[CallGuard], module: str) -> None:
        assert issubclass(form, CallGuard)
        assert form.__module__ == module

    @pytest.mark.parametrize("form", [CallGuard, SyncCallGuard, AsyncCallGuard])
    def test_a_guard_made_with_a_target_alone_stores_the_defaults(self, form: Type[CallGuard]) -> None:
        guard = form(SEGitError)

        assert guard.target is SEGitError
        assert guard.policy is None
        assert guard.cause is None
        assert guard.action is None
        assert guard.mapped == (SEException,)
        assert isinstance(guard.policies, RetryPolicyFile)

    @pytest.mark.parametrize("policy", ["http.default", RetryPolicy(attempts=3)])
    def test_a_guard_stores_what_it_is_given(self, policy: Union[str, RetryPolicy], tmp_path: Path) -> None:
        policies = RetryPolicyFile(tmp_path / "app.yaml")

        guard = CallGuard(
            SEGitError,
            policy=policy,
            cause="Git failed.",
            action="Run it again.",
            mapped=(SEGitError,),
            policies=policies,
        )

        assert guard.target is SEGitError
        assert guard.policy == policy
        assert guard.cause == "Git failed."
        assert guard.action == "Run it again."
        assert guard.mapped == (SEGitError,)
        assert guard.policies is policies

    def test_a_guard_made_in_a_class_body_reads_no_file_until_the_decorated_method_is_called(
        self, tmp_path: Path
    ) -> None:
        missing = RetryPolicyFile(tmp_path / "missing.yaml")
        calls: List[int] = []

        class Sample:
            @SyncCallGuard(SEGitError, policy="http.default", policies=missing)
            def double(self, value: int) -> int:
                calls.append(value)
                return value * 2

        sample = Sample()

        with pytest.raises(SECallPolicyInvalid):
            sample.double(2)
        assert calls == []

    def test_an_async_guard_made_in_a_class_body_reads_no_file_until_the_decorated_method_is_called(
        self, tmp_path: Path
    ) -> None:
        missing = RetryPolicyFile(tmp_path / "missing.yaml")
        calls: List[int] = []

        class Sample:
            @AsyncCallGuard(SEGitError, policy="http.default", policies=missing)
            async def double(self, value: int) -> int:
                calls.append(value)
                return value * 2

        sample = Sample()

        with pytest.raises(SECallPolicyInvalid):
            asyncio.run(sample.double(2))
        assert calls == []

    def test_a_guard_made_in_a_method_decorates_a_local_function(self, tmp_path: Path) -> None:
        guard = SyncCallGuard(SEGitError, policies=RetryPolicyFile(tmp_path / "missing.yaml"))

        @guard
        def double(value: int) -> int:
            return value * 2

        assert double(2) == 4

    def test_an_async_guard_made_in_a_method_decorates_a_local_function(self, tmp_path: Path) -> None:
        guard = AsyncCallGuard(SEGitError, policies=RetryPolicyFile(tmp_path / "missing.yaml"))

        @guard
        async def double(value: int) -> int:
            return value * 2

        assert asyncio.run(double(2)) == 4
