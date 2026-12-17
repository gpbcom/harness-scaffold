from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from tests.module.rule.hook.format.helpers import (
    FAIL,
    REWRITE,
    SLEEP,
    QuickFormatEditedHook,
    event,
    formatter,
    hook_set,
    write_script,
)


class TestFormatEditedHook:
    ORIGINAL = b"original\r\ncontent  \n"

    def test_the_hook_is_named_format_edited(self) -> None:
        assert FormatEditedHook.NAME == HookName.FORMAT_EDITED

    def test_the_matching_formatter_formats_only_the_edited_file(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "rewrite.py", REWRITE)
        (tmp_path / "a.py").write_bytes(self.ORIGINAL)
        (tmp_path / "b.py").write_bytes(self.ORIGINAL)
        hook = FormatEditedHook(sets=[hook_set([formatter(script)])])

        decision = asyncio.run(hook.decide(event(tmp_path, ["a.py"]), RuleHooksConfig()))

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert (tmp_path / "a.py").read_text(encoding="utf-8") == "formatted\n"
        assert (tmp_path / "b.py").read_bytes() == self.ORIGINAL

    def test_a_second_set_formats_the_path_only_it_matches(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "rewrite.py", REWRITE)
        (tmp_path / "app.ts").write_bytes(self.ORIGINAL)
        sets = [
            hook_set([formatter(script, name="py-format", pattern=r"\.py$")], pack="python"),
            hook_set([formatter(script, name="ts-format", pattern=r"\.ts$")], pack="typescript"),
        ]

        decision = asyncio.run(FormatEditedHook(sets=sets).decide(event(tmp_path, ["app.ts"]), RuleHooksConfig()))

        assert decision.verdict == HookVerdict.ALLOW
        assert (tmp_path / "app.ts").read_text(encoding="utf-8") == "formatted\n"

    def test_a_missing_tool_is_allowed_with_its_name_in_the_message(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_bytes(self.ORIGINAL)
        missing = formatter(tmp_path / "unused.py", name="missing")
        missing = missing.model_copy(update={"command": ["hscaffold-no-such-tool", "{file}"]})

        decision = asyncio.run(
            FormatEditedHook(sets=[hook_set([missing])]).decide(event(tmp_path, ["a.py"]), RuleHooksConfig())
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1
        assert "hscaffold-no-such-tool" in decision.messages[0]
        assert (tmp_path / "a.py").read_bytes() == self.ORIGINAL

    def test_a_path_no_formatter_matches_is_allowed_silently(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "rewrite.py", REWRITE)
        (tmp_path / "README.md").write_bytes(self.ORIGINAL)

        decision = asyncio.run(
            FormatEditedHook(sets=[hook_set([formatter(script)])]).decide(
                event(tmp_path, ["README.md"]), RuleHooksConfig()
            )
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert (tmp_path / "README.md").read_bytes() == self.ORIGINAL

    def test_a_failing_formatter_is_allowed_and_the_file_is_restored(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "fail.py", FAIL)
        (tmp_path / "a.py").write_bytes(self.ORIGINAL)

        decision = asyncio.run(
            FormatEditedHook(sets=[hook_set([formatter(script, name="breaker")])]).decide(
                event(tmp_path, ["a.py"]), RuleHooksConfig()
            )
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1
        assert "breaker" in decision.messages[0]
        assert "a.py" in decision.messages[0]
        assert "boom: cannot parse the file" in decision.messages[0]
        assert (tmp_path / "a.py").read_bytes() == self.ORIGINAL

    def test_a_missing_needed_file_is_allowed_and_named(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "rewrite.py", REWRITE)
        (tmp_path / "a.py").write_bytes(self.ORIGINAL)
        needing = formatter(script, needs=["pyproject.toml"])

        decision = asyncio.run(
            FormatEditedHook(sets=[hook_set([needing])]).decide(event(tmp_path, ["a.py"]), RuleHooksConfig())
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1
        assert "pyproject.toml" in decision.messages[0]
        assert (tmp_path / "a.py").read_bytes() == self.ORIGINAL

    def test_a_present_needed_file_lets_the_formatter_run(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "rewrite.py", REWRITE)
        (tmp_path / "a.py").write_bytes(self.ORIGINAL)
        (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")

        decision = asyncio.run(
            FormatEditedHook(sets=[hook_set([formatter(script, needs=["pyproject.toml"])])]).decide(
                event(tmp_path, ["a.py"]), RuleHooksConfig()
            )
        )

        assert decision.messages == []
        assert (tmp_path / "a.py").read_text(encoding="utf-8") == "formatted\n"

    def test_nothing_runs_when_formatting_is_switched_off(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "rewrite.py", REWRITE)
        (tmp_path / "a.py").write_bytes(self.ORIGINAL)

        decision = asyncio.run(
            FormatEditedHook(sets=[hook_set([formatter(script)])]).decide(
                event(tmp_path, ["a.py"]), RuleHooksConfig(format=False)
            )
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert (tmp_path / "a.py").read_bytes() == self.ORIGINAL

    @pytest.mark.parametrize(
        ("paths", "created"),
        [([], False), (["gone.py"], False)],
        ids=["no-paths", "file-does-not-exist"],
    )
    def test_nothing_to_format_is_allowed_without_a_message(
        self, tmp_path: Path, paths: List[str], created: bool
    ) -> None:
        script = write_script(tmp_path, "rewrite.py", REWRITE)

        decision = asyncio.run(
            FormatEditedHook(sets=[hook_set([formatter(script)])]).decide(event(tmp_path, paths), RuleHooksConfig())
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert (tmp_path / "gone.py").exists() is created

    def test_a_formatter_that_times_out_is_allowed_and_the_file_unchanged(self, tmp_path: Path) -> None:
        script = write_script(tmp_path, "sleep.py", SLEEP)
        (tmp_path / "a.py").write_bytes(self.ORIGINAL)

        decision = asyncio.run(
            QuickFormatEditedHook(sets=[hook_set([formatter(script, name="slowpoke")])]).decide(
                event(tmp_path, ["a.py"]), RuleHooksConfig()
            )
        )

        assert decision.verdict == HookVerdict.ALLOW
        assert len(decision.messages) == 1
        assert "slowpoke" in decision.messages[0]
        assert (tmp_path / "a.py").read_bytes() == self.ORIGINAL
