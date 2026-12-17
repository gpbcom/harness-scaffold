from __future__ import annotations

import sys
from pathlib import Path
from typing import ClassVar, List, Optional

from hscaffold.model.extension.pack.hook.formatter.formatter import HookFormatter
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.format.format import FormatEditedHook

REWRITE = "import sys, pathlib\npathlib.Path(sys.argv[1]).write_text('formatted\\n', encoding='utf-8')\n"
FAIL = (
    "import sys, pathlib\n"
    "pathlib.Path(sys.argv[1]).write_text('half written\\n', encoding='utf-8')\n"
    "print('boom: cannot parse the file')\n"
    "sys.exit(1)\n"
)
SLEEP = "import time\ntime.sleep(30)\n"


class QuickFormatEditedHook(FormatEditedHook):
    TIMEOUT_S: ClassVar[int] = 1


def write_script(root: Path, name: str, body: str) -> Path:
    path = root / "scripts" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


def formatter(
    script: Path, name: str = "fake-format", pattern: str = r"\.py$", needs: Optional[List[str]] = None
) -> HookFormatter:
    return HookFormatter(name=name, pattern=pattern, command=[sys.executable, str(script), "{file}"], needs=needs or [])


def hook_set(formatters: List[HookFormatter], pack: str = "demo") -> HookSet:
    return HookSet(pack=pack, formatters=formatters, checks=[])


def event(root: Path, paths: List[str]) -> HookEvent:
    return HookEvent(name=HookName.FORMAT_EDITED, tool="claude-code", cwd=str(root), paths=paths, agent_id=None)
