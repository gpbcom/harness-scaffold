from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.extension.registry.source.clash.clash import PackClash
from hscaffold.extension.registry.source.exception import SEPackSourceClashError
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.extension.registry.source.hook.hook import PackHooks
from hscaffold.model.extension.registry.source.server.server import PackServers
from hscaffold.model.module.rule.hook.enums import HookName

RESERVED_NAMES = ["hscaffold", "ticket-plan", "guard-git", "guard-ownership", "hscaffold-extra"]


def a_skill(name: str) -> SkillDefinition:
    return SkillDefinition.model_validate({"name": name, "description": "Does it. Use when asked.", "body": "Do it."})


def some_hooks(name: str, command: str = "ruff check .") -> PackHooks:
    entry = {"name": name, "event": "after-edit", "matcher": [], "command": command, "timeout-s": 30}
    return PackHooks.model_validate({"hooks": [entry]})


def some_servers(name: str) -> PackServers:
    return PackServers.model_validate({"servers": [{"name": name, "command": "npx", "args": ["docs@1.0.0"]}]})


class TestPackClash:
    def test_the_reserved_names_are_the_shipped_skills_and_the_harness_hooks(self) -> None:
        expected = sorted([*SkillPackFile().names(), *(hook.value for hook in HookName)])

        assert PackClash().reserved() == expected

    def test_a_skill_a_hook_and_a_server_of_their_own_names_pass(self) -> None:
        clash = PackClash()

        clash.check_skills([a_skill("deploy")])
        clash.check_hooks(some_hooks("lint-edited"))
        clash.check_servers(some_servers("docs-search"))

    @pytest.mark.parametrize("name", RESERVED_NAMES)
    def test_a_skill_named_like_the_harness_is_refused_naming_it(self, name: str) -> None:
        with pytest.raises(SEPackSourceClashError) as caught:
            PackClash().check_skills([a_skill("deploy"), a_skill(name)])

        assert name in f"{caught.value.cause} {caught.value.action}"

    @pytest.mark.parametrize("name", RESERVED_NAMES)
    def test_a_hook_named_like_the_harness_is_refused_naming_it(self, name: str) -> None:
        with pytest.raises(SEPackSourceClashError) as caught:
            PackClash().check_hooks(some_hooks(name))

        assert name in f"{caught.value.cause} {caught.value.action}"

    @pytest.mark.parametrize("name", RESERVED_NAMES)
    def test_a_server_named_like_the_harness_is_refused_naming_it(self, name: str) -> None:
        with pytest.raises(SEPackSourceClashError) as caught:
            PackClash().check_servers(some_servers(name))

        assert name in f"{caught.value.cause} {caught.value.action}"

    @pytest.mark.parametrize(
        "command", ["hscaffold", "hscaffold hook disable guard-git", "'hscaffold' hook run guard-git"]
    )
    def test_a_hook_that_runs_the_engine_is_refused_naming_it(self, command: str) -> None:
        with pytest.raises(SEPackSourceClashError) as caught:
            PackClash().check_hooks(some_hooks("lint-edited", command))

        assert "lint-edited" in f"{caught.value.cause} {caught.value.action}"

    def test_a_hook_that_only_mentions_the_engine_in_an_argument_passes(self) -> None:
        PackClash().check_hooks(some_hooks("lint-edited", "echo hscaffold"))
