from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path, PurePosixPath
from typing import Callable, List, NoReturn, Type

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable, SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec

RequestBuilder = Callable[[AgentTier, List[AgentTool]], AgentRequest]


class AiAdapterContract:
    """The checks every AI coding tool adapter passes, first-party and third-party alike.

    Each ``check_*`` method takes an adapter and what it needs, and raises ``AssertionError`` with a message that names
    the adapter's ID and the problem.
    """

    def _fail(self, adapter: AiToolAdapter, problem: str) -> NoReturn:
        raise AssertionError(f"Adapter {adapter.ID!r}: {problem}")

    def _require(self, adapter: AiToolAdapter, condition: bool, problem: str) -> None:
        if not condition:
            self._fail(adapter, problem)

    def _escapes(self, path: str) -> bool:
        parts = path.split("/")
        drive = len(path) > 1 and path[1] == ":"
        return (
            not path
            or "\\" in path
            or ".." in parts
            or path.startswith(("/", "~"))
            or drive
            or PurePosixPath(path).is_absolute()
        )

    def _undeclared(self, adapter: AiToolAdapter) -> List[AiToolScope]:
        declared = {spec.name for spec in adapter.scopes()}
        return [scope for scope in AiToolScope if scope not in declared]

    def check_scopes(self, adapter: AiToolAdapter) -> None:
        """Check that the scopes are declared, distinct, hold kinds and match ``describe``."""
        specs = adapter.scopes()
        names = [spec.name for spec in specs]
        self._require(adapter, bool(specs), "it declares no scope.")
        self._require(adapter, len(set(names)) == len(names), f"it declares a scope twice: {names}.")
        for spec in specs:
            self._require(adapter, bool(spec.kinds), f"the {spec.name.value} scope holds no kind.")
        self._require(
            adapter,
            adapter.describe().scopes == names,
            "describe().scopes differs from the scopes it declares.",
        )

    def check_target_paths(self, adapter: AiToolAdapter) -> None:
        """Check that every target path stays inside the root of its scope."""
        for spec in adapter.scopes():
            for kind in spec.kinds:
                path = adapter.target_path(kind, "sample", spec.name)
                self._require(
                    adapter,
                    not self._escapes(path),
                    f"the {kind.value} path {path!r} of the {spec.name.value} scope leaves its root.",
                )

    def check_undeclared_scope(
        self, adapter: AiToolAdapter, config: HarnessConfig, project_folder: Path, home_folder: Path
    ) -> None:
        """Check that a scope the adapter does not declare is refused and writes nothing."""
        for scope in self._undeclared(adapter):
            for attempt in ("scope", "target_path", "files"):
                try:
                    if attempt == "scope":
                        adapter.scope(scope)
                    elif attempt == "target_path":
                        adapter.target_path(FileKind.INSTRUCTIONS, "sample", scope)
                    else:
                        adapter.files(config, scope)
                except SEAdapterScopeUnsupported as error:
                    text = str(error)
                    supported = [spec.name.value for spec in adapter.scopes()]
                    self._require(
                        adapter,
                        scope.value in text and all(name in text for name in supported),
                        f"{attempt} refused the {scope.value} scope without naming it and {supported}: {text!r}.",
                    )
                else:
                    self._fail(adapter, f"{attempt} did not refuse the undeclared {scope.value} scope.")
        self._require(
            adapter,
            not list(project_folder.iterdir()) and not list(home_folder.iterdir()),
            "refusing a scope wrote a file.",
        )

    def check_global_scope(self, adapter: AiToolAdapter, config: HarnessConfig) -> None:
        """Check that nothing of one repository goes to the global scope."""
        for spec in adapter.scopes():
            if spec.name != AiToolScope.GLOBAL:
                continue
            for kind in spec.kinds:
                self._require(
                    adapter,
                    kind not in ScopeSpec.REPOSITORY_ONLY_KINDS,
                    f"the global scope allows the repository-only kind {kind.value}.",
                )
            for file in adapter.files(config, AiToolScope.GLOBAL):
                self._require(
                    adapter,
                    not file.repository_only,
                    f"the global scope holds the repository-only file {file.path!r}.",
                )

    def check_capabilities(self, adapter: AiToolAdapter) -> None:
        """Check that no capability is silently missing, double-counted or left without a replacement."""
        gaps = adapter.capability_gaps()
        self._require(
            adapter,
            not gaps,
            f"these capabilities are neither implemented nor reported as lacking: {[gap.value for gap in gaps]}.",
        )
        lacking = {lack.capability for lack in adapter.lacks()}
        both = sorted(capability.value for capability in lacking & set(adapter.CAPABILITIES))
        self._require(adapter, not both, f"these capabilities are both implemented and lacking: {both}.")
        for lack in adapter.lacks():
            self._require(
                adapter,
                bool(lack.replacement.strip()) and bool(lack.message.strip()),
                f"the lack of {lack.capability.value} has no replacement or message.",
            )

    def check_rate_limit(self, adapter: AiToolAdapter) -> None:
        """Check that a rate-limit answer is told by the output reader or listed as a lack."""
        declared = AdapterCapability.RATE_LIMIT_ANSWER in adapter.CAPABILITIES
        told = adapter.output_reader.tells_rate_limit()
        if declared and not told:
            self._fail(adapter, "it declares rate-limit-answer but its output reader tells no rate-limit answer.")
        if told and not declared:
            self._fail(
                adapter, "its output reader tells a rate-limit answer but it does not declare rate-limit-answer."
            )
        if not told:
            self._require(
                adapter,
                any(lack.capability == AdapterCapability.RATE_LIMIT_ANSWER for lack in adapter.lacks()),
                "it neither tells a rate-limit answer nor lists the lack of rate-limit-answer.",
            )

    def check_headless_commands(self, adapter_class: Type[AiToolAdapter], request_builder: RequestBuilder) -> None:
        """Check the headless command of each tier, for the read-only and the editing agent."""
        adapter: AiToolAdapter = adapter_class(executable=sys.executable)
        agents = [[AgentTool.READ, AgentTool.SEARCH], list(AgentTool)]
        for tier in AgentTier:
            for tools in agents:
                request = request_builder(tier, tools)
                if AdapterCapability.HEADLESS not in adapter.CAPABILITIES:
                    try:
                        adapter.headless_command(request)
                    except SEAdapterHeadlessUnavailable:
                        continue
                    self._fail(adapter, "it has no headless mode and did not raise SEAdapterHeadlessUnavailable.")
                command = adapter.headless_command(request)
                self._require(adapter, isinstance(command, HeadlessCommand), "headless_command returns no command.")
                self._require(adapter, bool(command.arguments), f"the {tier.value} command has no arguments.")
                self._require(adapter, isinstance(command.environment, dict), "the environment is no dict.")
                self._require(adapter, bool(command.working_folder), "the command has no working folder.")
                self._require(adapter, isinstance(command.stdin_text, str), "the stdin text is no string.")

    def check_missing_executable(self, adapter_class: Type[AiToolAdapter], tmp_path: Path) -> None:
        """Check that a missing executable is reported, never raised."""
        adapter: AiToolAdapter = adapter_class(executable=str(tmp_path / "missing-tool"))
        availability = asyncio.run(adapter.check_available())
        self._require(adapter, availability.installed is False, "a missing executable is reported as installed.")

    def check_instruction_files(self, adapter: AiToolAdapter, tmp_path: Path) -> None:
        """Check that an empty folder holds no instruction file and that reading writes nothing."""
        folder = tmp_path / "empty"
        folder.mkdir()
        self._require(adapter, adapter.instruction_files(folder) == [], "an empty folder holds instruction files.")
        self._require(adapter, not list(folder.iterdir()), "instruction_files wrote into the folder.")

    def check_forbidden_actions(self, adapter: AiToolAdapter) -> None:
        """Check that the forbidden actions are distinct, non-empty strings."""
        actions = adapter.forbidden_actions()
        self._require(adapter, isinstance(actions, list), "forbidden_actions is no list.")
        self._require(
            adapter,
            all(isinstance(action, str) and action.strip() for action in actions),
            f"forbidden_actions holds an empty or non-string item: {actions}.",
        )
        self._require(adapter, len(set(actions)) == len(actions), f"forbidden_actions repeats an action: {actions}.")

    def check_interface_version(self, adapter: AiToolAdapter) -> None:
        """Check that the adapter speaks version 1 of the interface."""
        self._require(adapter, adapter.INTERFACE_VERSION == "1", f"INTERFACE_VERSION is {adapter.INTERFACE_VERSION!r}.")
