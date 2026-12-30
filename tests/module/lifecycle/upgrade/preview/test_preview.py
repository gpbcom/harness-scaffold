from __future__ import annotations

from typing import List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.preview.preview import ChangePreview
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from tests.module.lifecycle.tty import TtyProbe

MANIFEST = ".hscaffold/manifest.json"


def a_preview(
    changes: List[Tuple[str, ChangeKind, Optional[str]]],
    engine_from: Optional[str] = "1.0.0",
    engine_to: Optional[str] = "2.0.0",
    overrides_kept: int = 0,
) -> ChangePreview:
    return ChangePreview(
        scope=AiToolScope.PROJECT,
        manifest=MANIFEST,
        engine_from=engine_from,
        engine_to=engine_to,
        changes=[FileChange(path=path, kind=kind, reason=reason) for path, kind, reason in sorted(changes)],
        overrides_kept=overrides_kept,
    )


def shown(preview: ChangePreview) -> str:
    probe = TtyProbe(interactive=False)
    UpgradePreview("upgrade", TerminalConsole(probe=probe)).display(preview)
    return probe.output.getvalue()


class TestUpgradePreview:
    def test_the_words_and_badges_of_each_kind(self) -> None:
        assert UpgradePreview.WORDS == {
            ChangeKind.ADDED: "added",
            ChangeKind.CHANGED: "changed",
            ChangeKind.REMOVED: "removed",
            ChangeKind.DRIFTED: "drifted",
            ChangeKind.ORPHAN: "orphan",
            ChangeKind.UNCHANGED: "unchanged",
            ChangeKind.KEPT: "kept",
        }
        assert UpgradePreview.LINES == {
            ChangeKind.ADDED: LineKind.DONE,
            ChangeKind.CHANGED: LineKind.RUNNING,
            ChangeKind.REMOVED: LineKind.SKIPPED,
            ChangeKind.DRIFTED: LineKind.WARNING,
            ChangeKind.ORPHAN: LineKind.INFORMATION,
            ChangeKind.KEPT: LineKind.INFORMATION,
        }

    def test_the_title_names_the_scope_and_both_engines(self) -> None:
        text = shown(a_preview([("a.md", ChangeKind.ADDED, "new managed file")]))
        assert "upgrade" in text
        assert "project scope" in text
        assert "engine 1.0.0 -> 2.0.0" in text

    def test_the_title_says_none_without_a_previous_engine(self) -> None:
        text = shown(a_preview([("a.md", ChangeKind.ADDED, None)], engine_from=None))
        assert "engine none -> 2.0.0" in text

    def test_the_title_leaves_the_engine_out_without_a_target(self) -> None:
        text = shown(a_preview([("a.md", ChangeKind.ADDED, None)], engine_to=None))
        assert "project scope" in text
        assert "engine" not in text

    def test_an_up_to_date_scope_says_so_with_its_counts(self) -> None:
        text = shown(
            a_preview([("a.md", ChangeKind.UNCHANGED, None), ("b.md", ChangeKind.UNCHANGED, None)], overrides_kept=3)
        )
        assert "Already up to date. 2 managed files, 3 overrides." in text
        assert "Changes to" not in text

    def test_an_up_to_date_scope_still_lists_its_orphans(self) -> None:
        text = shown(
            a_preview(
                [
                    ("a.md", ChangeKind.UNCHANGED, None),
                    (".hscaffold/overrides/x.md", ChangeKind.ORPHAN, "no managed file"),
                ]
            )
        )
        assert "Already up to date. 1 managed files, 0 overrides." in text
        assert "orphan  .hscaffold/overrides/x.md  no managed file" in text

    @pytest.mark.parametrize(
        ("kind", "reason"),
        [
            (ChangeKind.ADDED, "new managed file"),
            (ChangeKind.CHANGED, "template changed"),
            (ChangeKind.REMOVED, "no longer generated"),
        ],
    )
    def test_a_pending_change_line_has_its_word_path_and_reason(self, kind: ChangeKind, reason: str) -> None:
        text = shown(a_preview([("rules/one.md", kind, reason)]))
        assert f"{kind.value}  rules/one.md  {reason}" in text
        assert "Already up to date." not in text

    def test_a_line_without_a_reason_has_no_trailing_separator(self) -> None:
        text = shown(a_preview([("rules/one.md", ChangeKind.ADDED, None)]))
        assert any(line.rstrip().endswith("added  rules/one.md") for line in text.splitlines())

    def test_the_summary_counts_pending_and_drifted_files_and_the_unchanged_ones(self) -> None:
        text = shown(
            a_preview(
                [
                    ("a.md", ChangeKind.ADDED, None),
                    ("b.md", ChangeKind.DRIFTED, "edited by hand, skipped"),
                    ("c.md", ChangeKind.UNCHANGED, None),
                    ("d.md", ChangeKind.UNCHANGED, None),
                ],
                overrides_kept=2,
            )
        )
        assert "Changes to 2 managed files (2 unchanged)" in text
        assert "Overrides kept: 2     Scope: project     Manifest: .hscaffold/manifest.json" in text

    def test_pending_changes_come_in_path_order_then_orphans_then_the_drifted_block(self) -> None:
        text = shown(
            a_preview(
                [
                    ("z.md", ChangeKind.CHANGED, "template changed"),
                    ("a.md", ChangeKind.ADDED, "new managed file"),
                    (".hscaffold/overrides/o.md", ChangeKind.ORPHAN, "no managed file"),
                    ("m.md", ChangeKind.DRIFTED, "edited by hand, skipped"),
                ]
            )
        )
        positions = [
            text.index("added  a.md"),
            text.index("changed  z.md"),
            text.index("orphan  .hscaffold/overrides/o.md"),
            text.index("drifted  m.md  edited by hand, skipped"),
            text.index("Overrides kept:"),
        ]
        assert positions == sorted(positions)

    def test_only_drifted_files_still_show_the_list_and_not_the_up_to_date_line(self) -> None:
        text = shown(a_preview([("m.md", ChangeKind.DRIFTED, "not a managed file, skipped")]))
        assert "Changes to 1 managed files (0 unchanged)" in text
        assert "drifted  m.md  not a managed file, skipped" in text
        assert "Already up to date." not in text

    @pytest.mark.parametrize("reason", ["team-owned, kept", "team-owned, the harness now writes this path"])
    def test_a_kept_file_is_listed_after_the_pending_changes(self, reason: str) -> None:
        text = shown(
            a_preview(
                [
                    ("z.md", ChangeKind.CHANGED, "template changed"),
                    ("a.md", ChangeKind.KEPT, reason),
                ]
            )
        )
        assert f"kept  a.md  {reason}" in text
        assert text.index("changed  z.md") < text.index("kept  a.md")

    def test_an_up_to_date_scope_still_lists_its_kept_files_after_the_up_to_date_line(self) -> None:
        text = shown(
            a_preview(
                [
                    ("a.md", ChangeKind.UNCHANGED, None),
                    (".claude/skills/own/SKILL.md", ChangeKind.KEPT, "team-owned, kept"),
                ]
            )
        )
        line = "kept  .claude/skills/own/SKILL.md  team-owned, kept"
        assert line in text
        assert text.index("Already up to date.") < text.index(line)
        assert "Changes to" not in text
