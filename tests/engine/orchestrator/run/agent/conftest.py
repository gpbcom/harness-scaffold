from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


@pytest.fixture
def request_in_tmp(tmp_path: Path) -> AgentRequest:
    return AgentRequest(
        task_id="T9.01",
        tier=AgentTier.MID,
        prompt="Do the work. PROMPT-MARKER-4821",
        tools=[AgentTool.READ, AgentTool.SEARCH],
        worktree=str(tmp_path),
        timeout_s=30,
    )


@pytest.fixture
def done_script() -> str:
    return 'print(\'{"status": "done", "note": "STDOUT-MARKER-7763"}\')'


@pytest.fixture
def blocked_script() -> str:
    return 'print(\'{"status": "blocked"}\')'


@pytest.fixture
def no_status_script() -> str:
    return "print('{\"answer\": 1}')"


@pytest.fixture
def plain_text_script() -> str:
    return "print('All done.')"


@pytest.fixture
def exit_one_script() -> str:
    return "import sys\nprint('partial')\nsys.exit(1)"


@pytest.fixture
def silent_script() -> str:
    return "pass"


@pytest.fixture
def sleeping_script() -> str:
    return "import time\ntime.sleep(60)"


@pytest.fixture
def grandchild_script() -> str:
    return (
        "import subprocess, sys, time\n"
        "subprocess.Popen([sys.executable, '-c', 'import time\\ntime.sleep(60)'])\n"
        "time.sleep(60)"
    )
