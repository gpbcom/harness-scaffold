from __future__ import annotations

# Standard library imports
import io
import json
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
import hscaffold
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterError, SEAdapterHookEventUnreadable
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.flow import HookFlow


class HookContract:
    """The checks every adapter with a hook mapping passes (I-T13-01, REQ-T13-02).

    Each ``check_*`` method takes a mapping and what it needs, and raises ``AssertionError`` with a message that names
    the tool's ID and the problem.

    Attributes:
        PLACEHOLDER: What a recording holds where the working folder goes.
        GUARDS: The hooks that fail closed.
        SECRET: The credential the secret check plants.
        TEMPLATES: The shipped templates of each tool, from the folder of the adapters' templates.
        BROKEN_EVENTS: The events no mapping can read.
        EXPECTED: The command and the edited paths every tool's recording gives, by hook; a hook left out gives neither.
    """

    PLACEHOLDER: ClassVar[str] = "<cwd>"
    GUARDS: ClassVar[List[HookName]] = [
        HookName.GUARD_GIT,
        HookName.GUARD_CONFIRM,
        HookName.GUARD_OWNERSHIP,
        HookName.GUARD_ROLE,
    ]
    SECRET: ClassVar[str] = "sk-contract-planted-credential-4f9a1c"
    TEMPLATES: ClassVar[Dict[str, List[str]]] = {
        "claude-code": ["claude/settings.json", "claude/ci/settings.json"],
        "codex": ["codex/hooks.json"],
        "gemini": ["gemini/settings.json"],
        "cursor": ["cursor/cursor/hooks.json", "cursor/grok/hooks/hscaffold.json"],
    }
    BROKEN_EVENTS: ClassVar[Dict[str, str]] = {
        "not-json": "this is not json {",
        "not-an-object": '["cwd", "tool_name"]',
        "no-cwd": '{"tool_name": "Bash", "tool_input": {"command": "ls"}}',
    }
    EXPECTED: ClassVar[Dict[HookName, Tuple[Optional[str], List[str]]]] = {
        HookName.GUARD_GIT: ("git push origin main", []),
        HookName.GUARD_CONFIRM: ("hscaffold upgrade --yes", []),
        HookName.GUARD_OWNERSHIP: (None, ["src/app.py"]),
        HookName.FORMAT_EDITED: (None, ["src/app.py"]),
        HookName.CHECK_TOUCHED: (None, []),
        HookName.SYNC_BRANCHES: (None, []),
        HookName.GUARD_ROLE: ("git push origin main", []),
    }

    def _fail(self, mapping: HookMapping, problem: str) -> NoReturn:
        raise AssertionError(f"Tool {mapping.TOOL_ID!r}: {problem}")

    def _require(self, mapping: HookMapping, condition: bool, problem: str) -> None:
        if not condition:
            self._fail(mapping, problem)

    def _mode(self, name: HookName) -> HookMode:
        return HookMode.CI if name == HookName.GUARD_ROLE else HookMode.LOCAL

    def _fill(self, value: JsonValue, folder: str) -> JsonValue:
        if isinstance(value, str):
            return value.replace(self.PLACEHOLDER, folder)
        if isinstance(value, list):
            return [self._fill(item, folder) for item in value]
        if isinstance(value, dict):
            return {key: self._fill(item, folder) for key, item in value.items()}
        return value

    def _is_ci(self, base: Path, path: Path) -> bool:
        return "ci" in path.relative_to(base).parts

    def _calls(self, path: Path) -> List[Tuple[str, Optional[str], str]]:
        data = json.loads(path.read_text(encoding="utf-8"))
        return [(event, matcher, str(item["command"])) for event, matcher, item in self._items(data)]

    def _items(self, data: JsonValue) -> List[Tuple[str, Optional[str], Dict[str, JsonValue]]]:
        hooks = data.get("hooks", {}) if isinstance(data, dict) else {}
        found: List[Tuple[str, Optional[str], Dict[str, JsonValue]]] = []
        assert isinstance(hooks, dict), f"The hooks of a template are not an object: {hooks!r}."
        for event, entries in hooks.items():
            assert isinstance(entries, list), f"The entries of {event!r} are not a list: {entries!r}."
            for entry in entries:
                assert isinstance(entry, dict), f"An entry of {event!r} is not an object: {entry!r}."
                matcher = entry.get("matcher")
                assert matcher is None or isinstance(matcher, str), f"A matcher of {event!r} is not text: {matcher!r}."
                items = [entry] if "command" in entry else entry["hooks"]
                assert isinstance(items, list), f"The hooks of an entry of {event!r} are not a list: {items!r}."
                for item in items:
                    assert isinstance(item, dict), f"A hook of {event!r} is not an object: {item!r}."
                    command = item["command"]
                    assert isinstance(command, str), f"A command of {event!r} is not text: {command!r}."
                    if command.startswith("hscaffold hook"):
                        found.append((event, matcher, item))
        return found

    def _templates(self) -> Path:
        return Path(hscaffold.__file__).parent / "conf" / "templates" / "adapter" / "ai"

    def _command(self, mapping: HookMapping, name: HookName) -> str:
        command = f"hscaffold hook {name.value}"
        if mapping.TOOL_ID != "claude-code":
            command += f" --tool {mapping.TOOL_ID}"
        if name == HookName.GUARD_ROLE:
            command += " --mode ci"
        return command

    def _flow(self, raw: str) -> Tuple[HookFlow, io.StringIO, io.StringIO]:
        out, err = io.StringIO(), io.StringIO()
        return HookFlow(source=io.StringIO(raw), out=out, err=err), out, err

    def discover(self) -> Dict[str, HookMapping]:
        """Find the hook mapping of every AI tool adapter that has one, by the adapter's ID."""
        registry = Registry()
        found: Dict[str, HookMapping] = {}
        for name in registry.names(RegistryKind.AI_TOOL):
            adapter = registry.get(RegistryKind.AI_TOOL, name)()
            mapping = adapter.hook_mapping()
            if mapping is not None:
                found[adapter.ID] = mapping
        return found

    def recording(self, mapping: HookMapping) -> Dict[str, JsonValue]:
        """Read the recording of a tool: each wired hook name and the event in the tool's own shape."""
        path = Path(__file__).parent / "recording" / f"{mapping.TOOL_ID}.json"
        data: Dict[str, JsonValue] = json.loads(path.read_text(encoding="utf-8"))
        return data

    def raw_event(self, mapping: HookMapping, name: HookName, folder: Path) -> str:
        """Give the recorded event of a hook, with the real working folder where the placeholder stands."""
        return json.dumps(self._fill(self.recording(mapping)[name.value], str(folder)))

    def check_recording_covers_wirings(self, mapping: HookMapping) -> None:
        """Check that the recording holds one event for each wired hook, and no other."""
        recorded = sorted(self.recording(mapping))
        wired = sorted(name.value for name in mapping.WIRINGS)
        self._require(mapping, recorded == wired, f"the recording holds {recorded} but the wired hooks are {wired}.")

    def check_event(self, mapping: HookMapping, folder: Path) -> None:
        """Check that each recorded event is read into the same ``HookEvent`` whatever the tool, but for its id."""
        for name in mapping.WIRINGS:
            recorded = self.recording(mapping)[name.value]
            agent = recorded.get("agent_id") if isinstance(recorded, dict) else None
            command, paths = self.EXPECTED.get(name, (None, []))
            expected = HookEvent(
                name=name,
                tool=mapping.TOOL_ID,
                cwd=str(folder),
                paths=paths,
                agent_id=agent if isinstance(agent, str) else None,
                mode=self._mode(name),
                command=command,
            )
            event = mapping.read_event(name, self.raw_event(mapping, name, folder), self._mode(name))
            self._require(
                mapping,
                event.model_dump(exclude={"tool_name"}) == expected.model_dump(exclude={"tool_name"}),
                f"the {name.value} event reads as {event!r} and not as {expected!r}.",
            )

    def check_unreadable(self, mapping: HookMapping) -> None:
        """Check that the mapping refuses an event it cannot read with its own error."""
        for label, raw in self.BROKEN_EVENTS.items():
            try:
                mapping.read_event(HookName.GUARD_GIT, raw)
            except SEAdapterHookEventUnreadable:
                continue
            self._fail(mapping, f"read_event accepted the {label} event.")

    def check_refusal(self, mapping: HookMapping) -> None:
        """Check that a refusal gives the blocking answer, with the rule and the allowed way in the message."""
        messages = [
            "Rule broken: an agent never commits, merges or pushes (REQ-T08-04).",
            "Allowed way: ask the person to run the Git command.",
        ]
        for verdict in (HookVerdict.REFUSE, HookVerdict.REPORT):
            answer = mapping.write_decision(HookDecision(verdict=verdict, messages=messages))
            self._require(mapping, answer.exit_code == 2, f"a {verdict.value} exits {answer.exit_code}, not 2.")
            self._require(mapping, answer.stdout == "", f"a {verdict.value} writes {answer.stdout!r} on stdout.")
            self._require(
                mapping,
                answer.stderr == "".join(f"{message}\n" for message in messages),
                f"a {verdict.value} writes {answer.stderr!r} on stderr, which is not the messages.",
            )

    def check_allowance(self, mapping: HookMapping) -> None:
        """Check that an allowance exits 0 and writes nothing."""
        answer = mapping.write_decision(HookDecision(verdict=HookVerdict.ALLOW))
        self._require(mapping, answer.exit_code == 0, f"an allowance exits {answer.exit_code}, not 0.")
        self._require(mapping, answer.stdout == "" and answer.stderr == "", "an allowance writes something.")

    def check_broken_events(self, mapping: HookMapping, caplog: pytest.LogCaptureFixture) -> None:
        """Check that a guard refuses a broken event and says so, and that the other hooks allow it with a warning."""
        caplog.set_level(logging.DEBUG)
        for name in mapping.WIRINGS:
            for label, raw in self.BROKEN_EVENTS.items():
                flow, _, err = self._flow(raw)
                caplog.clear()
                code = flow.answer(name.value, False, mapping.TOOL_ID, self._mode(name))
                if name in self.GUARDS:
                    self._require(mapping, code == ExitCode.USAGE, f"{name.value} answered {code!r} to {label}.")
                    self._require(
                        mapping,
                        "could not be read" in err.getvalue(),
                        f"{name.value} did not say the event could not be read for {label}: {err.getvalue()!r}.",
                    )
                    continue
                self._require(mapping, code == ExitCode.SUCCESS, f"{name.value} answered {code!r} to {label}.")
                warned = any(record.levelno == logging.WARNING for record in caplog.records)
                self._require(mapping, warned, f"{name.value} did not log a warning for {label}.")

    def check_wiring(self, mapping: HookMapping) -> None:
        """Check that every hook is wired or lacking with a replacement, under the declared contract version."""
        self._require(
            mapping, mapping.CONTRACT_VERSION == "1", f"its contract version is {mapping.CONTRACT_VERSION!r}."
        )
        lacks: List[Lack] = []
        for name in HookName:
            try:
                entry = mapping.hook_event(name)
            except SEAdapterError:
                self._fail(mapping, f"{name.value} is neither wired nor lacking.")
            if isinstance(entry, HookWiring):
                wanted = mapping.WIRINGS.get(name)
                self._require(
                    mapping,
                    wanted is not None and (entry.event, entry.matcher) == wanted,
                    f"{name.value} is wired to {entry!r} and not to {wanted!r}.",
                )
                continue
            if not isinstance(entry, Lack):
                self._fail(mapping, f"{name.value} is neither wired nor lacking.")
            self._require(mapping, entry.capability == AdapterCapability.HOOKS, f"{name.value} lacks another thing.")
            self._require(
                mapping,
                bool(entry.replacement.strip()) and bool(entry.message.strip()),
                f"{name.value} lacks with no replacement or message.",
            )
            lacks.append(entry)
        self._require(mapping, mapping.hook_lacks()[: len(lacks)] == lacks, "hook_lacks() does not list the lacks.")

    def template_paths(self, mapping: HookMapping) -> List[Path]:
        """Give the shipped templates of a tool."""
        self._require(mapping, mapping.TOOL_ID in self.TEMPLATES, "the contract knows no template of this tool.")
        return [self._templates() / name for name in self.TEMPLATES[mapping.TOOL_ID]]

    def guard_entries(self, data: JsonValue) -> List[Tuple[HookName, Dict[str, JsonValue]]]:
        """Give each hook entry of a template's content that calls a guard, the entry being part of ``data``."""
        guards = {name.value: name for name in self.GUARDS}
        return [
            (guards[called], item)
            for _, _, item in self._items(data)
            if (called := str(item["command"]).split()[2]) in guards
        ]

    def check_fail_closed(self, mapping: HookMapping, paths: Optional[List[Path]] = None) -> None:
        """Check that each guard entry of the templates refuses on failure, or that the tool reports the lack."""
        if mapping.FAIL_CLOSED is None:
            lack = mapping.fail_closed_lack()
            if not isinstance(lack, Lack):
                self._fail(mapping, "it has no fail-closed form and reports no lack.")
            self._require(mapping, lack.capability == AdapterCapability.HOOKS, "its fail-closed lack is another.")
            self._require(
                mapping,
                bool(lack.replacement.strip()) and bool(lack.message.strip()),
                "its fail-closed lack has no replacement or message.",
            )
            return
        key, value = mapping.FAIL_CLOSED
        for path in self.template_paths(mapping) if paths is None else paths:
            for name, entry in self.guard_entries(json.loads(path.read_text(encoding="utf-8"))):
                self._require(
                    mapping,
                    entry.get(key) == value,
                    f"the template {path.as_posix()} calls {name.value} without {key!r} set to {value!r}.",
                )

    def check_templates(self, mapping: HookMapping) -> None:
        """Check that the shipped templates call each wired hook at its event and matcher, and no other name."""
        base = self._templates()
        paths = self.template_paths(mapping)
        catalogue = {name.value for name in HookName}
        for path in paths:
            for _, _, command in self._calls(path):
                called = command.split()[2]
                self._require(mapping, called in catalogue, f"{path.name} calls {called!r}, outside the catalogue.")
                self._require(
                    mapping,
                    HookName(called) in mapping.WIRINGS,
                    f"{path.name} calls {called}, which the mapping lacks.",
                )
                self._require(
                    mapping,
                    self._is_ci(base, path) == (called == HookName.GUARD_ROLE.value),
                    f"{path.name} calls {called} in the wrong settings, guard-role is for the CI settings only.",
                )
        for name, (event, matcher) in mapping.WIRINGS.items():
            wanted = (event, matcher, self._command(mapping, name))
            found = [
                call
                for path in paths
                if self._is_ci(base, path) == (name == HookName.GUARD_ROLE)
                for call in self._calls(path)
            ]
            self._require(mapping, wanted in found, f"no template calls {wanted!r}, they call {found!r}.")

    def check_no_secret(
        self,
        mapping: HookMapping,
        folder: Path,
        caplog: pytest.LogCaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Check that a credential planted in the environment and in each event is in no output and no log."""
        caplog.set_level(logging.DEBUG)
        monkeypatch.setenv("HSCAFFOLD_CONTRACT_TOKEN", self.SECRET)
        pushed = f"git push https://user:{self.SECRET}@example.com/repo.git"
        for name in mapping.WIRINGS:
            event = self._fill(self.recording(mapping)[name.value], str(folder))
            if isinstance(event, dict):
                event["token"] = self.SECRET
                tool_input = event.get("tool_input")
                if isinstance(tool_input, dict):
                    tool_input["command"] = pushed
                elif "command" in event:
                    event["command"] = pushed
            for raw in (json.dumps(event), f"{{broken {self.SECRET}"):
                flow, out, err = self._flow(raw)
                flow.answer(name.value, False, mapping.TOOL_ID, self._mode(name))
                self._require(mapping, self.SECRET not in out.getvalue(), f"{name.value} wrote it on out.")
                self._require(mapping, self.SECRET not in err.getvalue(), f"{name.value} wrote it on err.")
                self._require(mapping, self.SECRET not in caplog.text, f"{name.value} logged it.")
