from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.lack.lack import Lack


class TestAntigravityAdapterLacks:
    def test_the_lacks_of_the_tool_itself_are_listed_in_order_with_their_texts(self) -> None:
        lacks = AntigravityAdapter().lacks()

        assert [lack for lack in lacks if lack.capability != AdapterCapability.SKILL_INVOCATION] == [
            Lack(
                capability=AdapterCapability.COMMANDS,
                replacement="The harness's commands are installed as skills in .agents/skills/.",
                message="Antigravity CLI has no commands folder.",
            ),
            Lack(
                capability=AdapterCapability.PERMISSIONS,
                replacement=(
                    "The guards are written in .agents/hooks.json as hooks that refuse through their JSON answer, "
                    "and the Git hooks refuse the pushes to long-lived branches."
                ),
                message=(
                    "Antigravity CLI reads its permissions only from the user's own settings, "
                    "with no project permissions file."
                ),
            ),
            Lack(
                capability=AdapterCapability.STRUCTURED_OUTPUT,
                replacement=(
                    "The orchestrator reads the JSON envelope of agy -p --output-format json "
                    "and parses the answer text as the result."
                ),
                message="Antigravity CLI cannot hold its answer to a JSON schema.",
            ),
            Lack(
                capability=AdapterCapability.TOOL_LIMITS,
                replacement=(
                    "Each agent of .agents/agents/ lists its tools, and the orchestrator's checks at hand-back "
                    "catch a change an agent was not allowed to make."
                ),
                message="The agy -p command takes no documented tool list for one run.",
            ),
            Lack(
                capability=AdapterCapability.RATE_LIMIT_ANSWER,
                replacement="A rate-limited run ends as a failed run, and no hold is reported from the tool.",
                message=(
                    "Antigravity CLI does not tell a rate-limit answer. "
                    "A rate-limited run ends as a failed run, and no hold is reported from the tool."
                ),
            ),
            Lack(
                capability=AdapterCapability.REASONING_LEVELS,
                replacement="The tier's model alone, with the provider's default reasoning.",
                message="Antigravity CLI has no setting for a reasoning level, so the level is ignored.",
            ),
            Lack(
                capability=AdapterCapability.TURN_LIMIT,
                replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.",
                message="Antigravity CLI has no turn limit, so the engine's time limit stands in for it.",
            ),
            *[
                Lack(capability=capability, replacement=replacement, message=message.format(name="Antigravity CLI"))
                for capability, replacement, message in AiToolAdapter.DESKTOP_LACKS
            ],
        ]

    def test_the_five_default_desktop_lacks_end_the_list_and_the_profile_has_none(self) -> None:
        adapter = AntigravityAdapter()

        assert adapter.lacks()[-5:] == [
            Lack(capability=capability, replacement=replacement, message=message.format(name=adapter.DISPLAY_NAME))
            for capability, replacement, message in AiToolAdapter.DESKTOP_LACKS
        ]
        assert [lack.capability.value for lack in adapter.lacks()[-5:]] == [
            "plugin-bundle",
            "mcp-client",
            "notify",
            "scheduled-run",
            "conversation",
        ]
        assert all("not documented" in lack.message for lack in adapter.lacks()[-5:])
        assert adapter.desktop_profile().has() == []

    def test_the_lack_of_the_invocation_setting_is_reported_once(self) -> None:
        capabilities = [lack.capability for lack in AntigravityAdapter().lacks()]

        assert capabilities.count(AdapterCapability.SKILL_INVOCATION) == 1
        assert AdapterCapability.SKILL_INVOCATION not in AntigravityAdapter.CAPABILITIES

    def test_no_capability_gap_is_left_unreported(self) -> None:
        assert AntigravityAdapter().capability_gaps() == []

    def test_no_lacking_capability_is_declared(self) -> None:
        lacking = {lack.capability for lack in AntigravityAdapter().lacks()}

        assert not (set(AntigravityAdapter.CAPABILITIES) & lacking)

    def test_the_permissions_lack_names_the_missing_file_and_the_hooks_replacement(self) -> None:
        lack = AntigravityAdapter().lacks()[1]

        assert "no project permissions file" in lack.message
        assert ".agents/hooks.json" in lack.replacement
        assert "JSON answer" in lack.replacement

    def test_the_missing_rate_limit_answer_is_listed_as_a_lack_and_nothing_is_marked(self) -> None:
        adapter = AntigravityAdapter()
        found = [lack for lack in adapter.lacks() if lack.capability == AdapterCapability.RATE_LIMIT_ANSWER]

        assert found == [
            Lack(
                capability=AdapterCapability.RATE_LIMIT_ANSWER,
                replacement="A rate-limited run ends as a failed run, and no hold is reported from the tool.",
                message=(
                    "Antigravity CLI does not tell a rate-limit answer. "
                    "A rate-limited run ends as a failed run, and no hold is reported from the tool."
                ),
            )
        ]
        assert adapter.output_reader.tells_rate_limit() is False

    def test_the_ci_lack_is_headless_only(self) -> None:
        assert AntigravityAdapter().ci_lacks() == [
            Lack(
                capability=AdapterCapability.HEADLESS,
                replacement=(
                    "No agent of Antigravity CLI is started in CI, and the pipeline runs its checks without it."
                ),
                message="Antigravity CLI has no documented sign-in for CI.",
            )
        ]
        assert AdapterCapability.HEADLESS in AntigravityAdapter.CAPABILITIES

    def test_the_user_home_is_never_touched(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness_config: HarnessConfig
    ) -> None:
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        adapter = AntigravityAdapter()

        returned: List[str] = []
        for scope in adapter.scopes():
            returned.extend(spec.path for spec in adapter.files(harness_config, scope.name))
            for kind in scope.kinds:
                returned.append(adapter.target_path(kind, "hscaffold", scope.name))
        adapter.lacks()
        adapter.ci_lacks()

        assert list(home.iterdir()) == []
        assert AntigravityAdapter.USER_SETTINGS_PATH not in returned
        assert not any("antigravity-cli" in path or "settings.json" in path for path in returned)

    @pytest.mark.parametrize("folder", ["empty", "missing"])
    def test_an_empty_or_missing_folder_has_no_instruction_files(self, tmp_path: Path, folder: str) -> None:
        root = tmp_path / folder
        if folder == "empty":
            root.mkdir()

        assert AntigravityAdapter().instruction_files(root) == []
        assert list(tmp_path.iterdir()) == ([root] if folder == "empty" else [])

    def test_the_instruction_files_are_listed_in_order_and_the_tree_is_unchanged(self, tmp_path: Path) -> None:
        for name in ["AGENTS.md", ".agents/rules/b.md", ".agents/rules/a.md", ".agents/agents/planner.md"]:
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x", encoding="utf-8")
        (tmp_path / ".agents" / "hooks.json").write_text("{}", encoding="utf-8")
        before = sorted(str(path.relative_to(tmp_path)) for path in tmp_path.rglob("*"))

        files = AntigravityAdapter().instruction_files(tmp_path)

        assert files == [
            tmp_path / "AGENTS.md",
            tmp_path / ".agents" / "rules" / "a.md",
            tmp_path / ".agents" / "rules" / "b.md",
            tmp_path / ".agents" / "agents" / "planner.md",
        ]
        assert sorted(str(path.relative_to(tmp_path)) for path in tmp_path.rglob("*")) == before

    def test_the_forbidden_actions_are_the_class_constant_and_hold_git_writes(self) -> None:
        actions = AntigravityAdapter().forbidden_actions()

        assert actions == list(AntigravityAdapter.FORBIDDEN_ACTIONS)
        assert len(actions) == len(set(actions))
        assert all(action.strip() for action in actions)
        assert "git push" in actions
        assert "git commit" in actions

    def test_a_valid_envelope_gives_its_text(self) -> None:
        stdout = json.dumps({"response": "Done.", "error": None})

        assert AntigravityAdapter().read_output(stdout, "", 0).text == "Done."

    def test_an_empty_stdout_is_refused_with_the_adapter_id(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as caught:
            AntigravityAdapter().read_output("", "", 0)

        assert caught.value.adapter_id == "antigravity"
