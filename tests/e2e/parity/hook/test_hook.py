from __future__ import annotations

# Standard library imports
import io
import json
import sys
from pathlib import Path
from typing import Callable, Dict, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.formatter.formatter import HookFormatter
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.enums import HookMode, HookName
from hscaffold.module.rule.hook.check.check import CheckTouchedHook
from hscaffold.module.rule.hook.flow import HookFlow
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.guard.ownership.ownership import GuardOwnershipHook
from hscaffold.module.rule.hook.hook import Hook
from hscaffold.module.rule.hook.set.set import HookSetFile
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.helpers import a_task

FORMATTER = (
    "import sys\n"
    "from pathlib import Path\n"
    "target = Path(sys.argv[1])\n"
    "target.write_text(target.read_text(encoding='utf-8').replace('  ', ' '), encoding='utf-8')\n"
)
CHECK = (
    "import sys\n"
    "from pathlib import Path\n"
    "bad = [name for name in sys.argv[1:] if 'broken' in Path(name).read_text(encoding='utf-8')]\n"
    "print('\\n'.join(bad))\n"
    "sys.exit(1 if bad else 0)\n"
)


class TestHookParity:
    def _fire(self, hook: Hook, event: Dict[str, JsonValue]) -> Tuple[ExitCode, str]:
        err = io.StringIO()
        flow = HookFlow(hooks=[hook], source=io.StringIO(json.dumps(event)), out=io.StringIO(), err=err)
        code = flow.answer(hook.NAME.value, False, "claude-code", HookMode.LOCAL)
        return code, err.getvalue()

    def test_an_edited_file_alone_is_formatted(self, project: Path, write: Callable[[Path, str, str], Path]) -> None:
        """Proves the parity rows of ``TKT-13`` and ``.claude/hooks/format_edited.py``."""
        script = write(project.parent, "tools/format.py", FORMATTER)
        formatter = HookFormatter(name="squeeze", pattern=r"\.py$", command=[sys.executable, str(script), "{file}"])
        edited = write(project, "src/demo/edited.py", "a  =  1\n")
        other = write(project, "src/demo/other.py", "b  =  2\n")
        hook = FormatEditedHook(sets=[HookSet(pack="python", formatters=[formatter], checks=[])])

        event: Dict[str, JsonValue] = {
            "cwd": str(project),
            "tool_name": "Write",
            "tool_input": {"file_path": str(edited)},
        }
        code, _ = self._fire(hook, event)

        assert code == ExitCode.SUCCESS
        assert edited.read_text(encoding="utf-8") == "a = 1\n"
        assert other.read_text(encoding="utf-8") == "b  =  2\n"

    def test_the_python_pack_gives_a_formatter_and_checks_for_python_files(self) -> None:
        """Proves the parity row of ``.claude/hooks/format_edited.py``."""
        python = next(hook_set for hook_set in HookSetFile().installed() if hook_set.pack == "python")

        assert [formatter.name for formatter in python.formatters] == ["ruff format"]
        assert {"ruff check", "ruff format check", "mypy"} <= {check.name for check in python.checks}

    def test_a_worker_is_sent_back_at_most_twice_and_the_main_checkout_is_left_alone(
        self, project: Path, write: Callable[[Path, str, str], Path], git: Callable[..., str]
    ) -> None:
        """Proves the parity rows of ``TKT-13`` and ``.claude/hooks/check_touched.py``."""
        script = write(project.parent, "tools/check.py", CHECK)
        check = HookCheck(
            name="no broken word",
            pattern=r"\.py$",
            command=[sys.executable, str(script), "{files}"],
            needs=[],
            cost_class=CostClass.LIGHT,
        )
        sets = [HookSet(pack="python", formatters=[], checks=[check])]
        git(project, "init", "-q")
        git(project, "add", "-A")
        git(project, "commit", "-q", "-m", "first")
        worktree = project.parent / "worker"
        git(project, "worktree", "add", "-q", "--detach", str(worktree))
        write(project, "src.py", "broken\n")
        write(worktree, "src.py", "broken\n")

        main_code, _ = self._fire(CheckTouchedHook(sets=sets), {"cwd": str(project)})
        answers = [self._fire(CheckTouchedHook(sets=sets), {"cwd": str(worktree)}) for _ in range(3)]

        assert main_code == ExitCode.SUCCESS
        assert [code for code, _ in answers] == [ExitCode.USAGE, ExitCode.USAGE, ExitCode.SUCCESS]
        assert "src.py" in answers[0][1]
        assert "the verifier will report them" in answers[2][1]

    def test_a_write_to_the_file_of_another_task_of_the_wave_is_refused(self, project: Path) -> None:
        """Proves the parity row of ``.claude/hooks/guard_ownership.py``."""
        plan_folder = project / "docs" / "tickets" / "T9.01"
        plan_folder.mkdir(parents=True)
        TicketPlanFile(plan_folder).write(
            "A title",
            [
                a_task("K01", agent="test-writer", files=["src/a.py"]),
                a_task("K02", agent="test-writer", files=["src/b.py"]),
            ],
        )
        worktree = project.parent / f".{project.name}{WorktreeFolder.SUFFIX}" / "T9.01-K01"
        worktree.mkdir(parents=True)

        def writing(name: str) -> Dict[str, JsonValue]:
            return {"cwd": str(worktree), "tool_name": "Write", "tool_input": {"file_path": str(worktree / name)}}

        own, _ = self._fire(GuardOwnershipHook(), writing("src/a.py"))
        other, message = self._fire(GuardOwnershipHook(), writing("src/b.py"))

        assert own == ExitCode.SUCCESS
        assert other == ExitCode.USAGE
        assert "owned by the task K02" in message

    def test_claude_code_calls_the_three_hooks_on_its_events(self) -> None:
        """Proves the parity row of ``TKT-13``."""
        flow = HookFlow()
        mapping = flow.tools.mapping("claude-code")
        wired = [HookName.FORMAT_EDITED, HookName.CHECK_TOUCHED, HookName.GUARD_OWNERSHIP]

        events = [getattr(mapping.hook_event(name), "event", None) for name in wired]

        assert events == ["PostToolUse", "SubagentStop", "PreToolUse"]
