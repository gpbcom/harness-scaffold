from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Callable, Dict

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.interview.exception import SEInterviewToolMissing
from hscaffold.module.setup.interview.interview import Interview
from tests.module.lifecycle.tty import TtyProbe

SKILL = ".claude/skills/interview/SKILL.md"
RECORD = "docs/INTERVIEW.md"
TOPICS = ["FT-01", "TT-01", "TT-02"]


def files(folder: Path) -> Dict[str, str]:
    return {
        str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


class TestInterviewStart:
    def test_a_non_interactive_console_is_refused_and_the_folder_is_untouched(
        self, roots: ScopeRoots, probe: TtyProbe, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config()
        probe.interactive = False
        before = files(roots.project)
        with pytest.raises(SETerminalNonInteractiveError):
            build().interview()
        assert files(roots.project) == before
        assert files(roots.home) == {}

    def test_the_skill_is_written_and_listed_in_the_manifest(
        self, roots: ScopeRoots, probe: TtyProbe, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config()
        assert build().interview() == ExitCode.SUCCESS
        assert (roots.project / SKILL).is_file()
        manifest = (roots.project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8")
        assert json.loads(manifest)
        assert SKILL in manifest
        assert Interview.SKILL_WRITTEN.format(path=SKILL) in probe.output.getvalue()

    def test_the_record_lists_every_topic_pending_with_the_header(
        self, roots: ScopeRoots, probe: TtyProbe, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config()
        build().interview()
        text = (roots.project / RECORD).read_text(encoding="utf-8")
        assert "# Interview record: acme-api" in text
        assert "2026-12-03" in text
        assert "claude-code" in text
        for topic in TOPICS:
            assert topic in text
        assert text.count("pending") >= len(TOPICS)
        assert Interview.RECORD_CREATED.format(path=RECORD) in probe.output.getvalue()

    def test_the_next_step_names_the_tool(
        self, probe: TtyProbe, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config()
        build().interview()
        assert Interview.NEXT_STEP.format(tool="claude-code") in probe.output.getvalue()

    def test_a_second_run_writes_no_skill_and_keeps_the_record(
        self, roots: ScopeRoots, probe: TtyProbe, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config()
        build().interview()
        before = files(roots.project)
        probe.output.truncate(0)
        probe.output.seek(0)
        assert build().interview() == ExitCode.SUCCESS
        assert files(roots.project) == before
        output = probe.output.getvalue()
        assert Interview.RECORD_KEPT.format(path=RECORD) in output
        assert Interview.SKILL_WRITTEN.format(path=SKILL) not in output

    def test_no_ai_tool_is_refused(
        self, roots: ScopeRoots, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config([])
        with pytest.raises(SEInterviewToolMissing):
            build().interview()
        assert not (roots.project / RECORD).exists()

    def test_a_tool_not_in_the_configuration_is_refused(
        self, roots: ScopeRoots, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config(["claude-code"])
        with pytest.raises(SEInterviewToolMissing):
            build(tool=AiToolId.CODEX).interview()
        assert not (roots.project / SKILL).exists()

    def test_without_harness_yaml_no_skill_is_written_and_the_record_is_created(
        self, roots: ScopeRoots, probe: TtyProbe, build: Callable[..., Interview]
    ) -> None:
        assert build().interview() == ExitCode.SUCCESS
        assert Interview.NO_CONFIG in probe.output.getvalue()
        assert not (roots.project / ".claude").exists()
        text = (roots.project / RECORD).read_text(encoding="utf-8")
        assert f"# Interview record: {roots.project.name}" in text

    def test_without_a_source_the_record_lists_no_topic(
        self, roots: ScopeRoots, probe: TtyProbe, write_config: Callable[..., None], build: Callable[..., Interview]
    ) -> None:
        write_config()
        assert build(with_source=False).interview() == ExitCode.SUCCESS
        assert Interview.NO_CATALOGUE in probe.output.getvalue()
        text = (roots.project / RECORD).read_text(encoding="utf-8")
        for topic in TOPICS:
            assert topic not in text
