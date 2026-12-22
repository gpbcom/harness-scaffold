from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from tests.command.claim.stand_in_tool import StandInTool

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
TICKET = "T9.99"
TOOL_ID = "99"
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
  board: true
team:
  people:
  - id: ana
    name: Ana Martin
    git-account: ana-martin
    pm-account: ana
    roles: [lead]
  - id: ben
    name: Ben Hart
    git-account: ben-hart
    pm-account: ben
    roles: [developer]
  roles:
  - name: lead
    take-over: true
  - name: developer
  approvers:
    plan: [lead]
    push: [lead]
    release: [lead]
"""


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "project"
    (root / ".git").mkdir(parents=True)
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    record = BoardRecord(roadmap_id=TICKET, kind=BoardItemKind.TICKET, title="A ticket", tool_id=TOOL_ID)
    BoardFile(root).write(BoardRegister(items=[record]))
    monkeypatch.chdir(root)
    return root


@pytest.fixture
def home(tmp_path: Path, project: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    monkeypatch.setenv("HOME", str(folder))
    monkeypatch.setenv("USERPROFILE", str(folder))
    monkeypatch.setenv("APPDATA", str(folder / "AppData" / "Roaming"))
    PersonalSettingsFile(home=folder).record_me("ana")
    return folder


@pytest.fixture
def tool() -> StandInTool:
    stand_in = StandInTool()
    stand_in.add_account("ana", "Ana Martin")
    stand_in.add_account("ben", "Ben Hart")
    stand_in.add_item(TOOL_ID, TICKET)
    return stand_in


@pytest.fixture
def lookup(home: Path, tool: StandInTool, monkeypatch: pytest.MonkeyPatch) -> AdapterLookup:
    real = AdapterLookup()

    def project_tool(config: HarnessConfig, mapping: Optional[ColumnMapping] = None) -> StandInTool:
        return tool

    monkeypatch.setattr(real, "project_tool", project_tool)
    return real
