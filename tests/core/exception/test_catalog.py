from __future__ import annotations

# Standard library imports
import importlib
import inspect
import pkgutil
from typing import ClassVar, List, Type

# Third-party imports
import pytest

# First-party imports
import hscaffold
from hscaffold.core.exception import SEError, SEException, SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode


class TestExceptionCatalog:
    CAUSE: ClassVar[str] = "Cannot read harness.yaml."
    ACTION: ClassVar[str] = "Fix the file, then run hscaffold again."

    def _catalog(self) -> List[Type[BaseException]]:
        found: List[Type[BaseException]] = []
        for info in pkgutil.walk_packages(hscaffold.__path__, "hscaffold."):
            module = importlib.import_module(info.name)
            for _, member in inspect.getmembers(module, inspect.isclass):
                if not issubclass(member, BaseException):
                    continue
                if member.__module__.startswith("hscaffold") and member not in found:
                    found.append(member)
        return sorted(found, key=lambda item: f"{item.__module__}.{item.__qualname__}")

    def _failures(self, check: str) -> List[str]:
        failed: List[str] = []
        for exception_class in self._catalog():
            name = f"{exception_class.__module__}.{exception_class.__qualname__}"
            if not self._holds(check, exception_class):
                failed.append(name)
        return failed

    def _build(self, exception_class: Type[SEException]) -> SEException:
        parameters = inspect.signature(exception_class).parameters
        if "adapter_id" in parameters and "operation" in parameters:
            return exception_class("github", "merge", self.CAUSE, self.ACTION)  # type: ignore[call-arg]
        if "adapter_id" in parameters:
            return exception_class("claude-code", self.CAUSE, self.ACTION)  # type: ignore[call-arg]
        if "task_id" in parameters and "field" in parameters:
            return exception_class("K01", "Claude Code", "reviewer", "status", self.CAUSE, self.ACTION)  # type: ignore[call-arg]
        if "task_id" in parameters and "status" in parameters:
            return exception_class("K01", "Claude Code", "blocked", self.CAUSE, self.ACTION)  # type: ignore[call-arg]
        if "task_id" in parameters and "tool" in parameters:
            return exception_class("K01", "Claude Code", self.CAUSE, self.ACTION)  # type: ignore[call-arg]
        if "kind" in parameters and "tool" in parameters:
            return exception_class("reviewer", "second-tool", self.CAUSE, self.ACTION)  # type: ignore[call-arg]
        if next(iter(parameters)) == "task_ids":
            return exception_class(["K01"], self.CAUSE, self.ACTION)  # type: ignore[call-arg, arg-type]
        if next(iter(parameters)) == "changed":
            return exception_class(["app.py"], self.CAUSE, self.ACTION)  # type: ignore[call-arg, arg-type]
        if next(iter(parameters)) == "paths":
            return exception_class(["app.py"], self.CAUSE, self.ACTION)  # type: ignore[call-arg, arg-type]
        if "pack_id" in parameters:
            return exception_class("fake", self.CAUSE, self.ACTION)  # type: ignore[call-arg]
        return exception_class(self.CAUSE, self.ACTION)

    def _holds(self, check: str, exception_class: Type[BaseException]) -> bool:
        if check == "name":
            return exception_class.__name__.startswith("SE")
        if check == "root":
            return issubclass(exception_class, SEException)
        if not issubclass(exception_class, SEException):
            return False
        error = self._build(exception_class)
        if check == "exit-code-class":
            return exception_class.EXIT_CODE in (ExitCode.FAILURE, ExitCode.USAGE)
        if check == "message":
            lines = error.message.split("\n")
            return lines == [self.CAUSE, self.ACTION] and all(line.endswith(".") for line in lines)
        if check == "exit-code":
            return error.exit_code == exception_class.EXIT_CODE
        return str(error) == error.message

    def test_the_catalogue_holds_the_three_roots(self) -> None:
        catalogue = self._catalog()
        for root in (SEException, SEError, SEInvalidModelException):
            assert root in catalogue

    @pytest.mark.parametrize(
        "check",
        ["name", "root", "exit-code-class", "message", "exit-code", "str"],
    )
    def test_every_exception_class_keeps_the_contract(self, check: str) -> None:
        failed = self._failures(check)
        assert failed == [], f"Exception classes failing the {check} check: {failed}"
