from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, List, Optional

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.registry.source.exception import SEPackSourceLockError
from hscaffold.extension.registry.source.index.index import PackIndexFile
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.withdrawal.withdrawal import PackWithdrawalCheck

REASON = "It leaks tokens."
FIX = "Remove the pack, or replace it with another one."


def _checks(root: Path) -> List[DoctorCheck]:
    config = HarnessConfigFile().load(root / "harness.yaml")
    return asyncio.run(PackWithdrawalCheck(root).checks(config))


def _warning(name: str, url: str, reason: str) -> DoctorCheck:
    return DoctorCheck(
        section=CheckSection.PROJECT_SCOPE,
        status=CheckStatus.WARN,
        subject=name,
        detail=f"withdrawn from the pack index {url}@v1: {reason}",
        fix=FIX,
    )


def _assert_index_warning(checks: List[DoctorCheck]) -> None:
    assert len(checks) == 1
    assert checks[0].section == CheckSection.PROJECT_SCOPE
    assert checks[0].status == CheckStatus.WARN
    assert checks[0].subject == "packs.index"
    assert checks[0].fix


class TestPackWithdrawalCheck:
    def test_the_index_and_the_lock_file_default_to_ones_of_the_project(self, roots: ScopeRoots) -> None:
        check = PackWithdrawalCheck(roots.project)
        assert check.root == roots.project
        assert isinstance(check.index, PackIndexFile)
        assert check.index.root == roots.project
        assert isinstance(check.lock, PackLockFile)

    def test_a_withdrawn_pinned_pack_is_one_warning_with_the_reason(
        self, roots: ScopeRoots, publish_index: Callable, configure: Callable, pin: Callable
    ) -> None:
        url = publish_index({"security-rules": REASON})
        configure(roots.project, [url])
        pin(roots.project, {"security-rules": url})
        assert _checks(roots.project) == [_warning("security-rules", url, REASON)]

    def test_each_withdrawn_pin_has_its_own_warning_and_the_others_have_none(
        self, roots: ScopeRoots, publish_index: Callable, configure: Callable, pin: Callable
    ) -> None:
        url = publish_index({"api-rules": "Unmaintained.", "docs-rules": None, "security-rules": REASON})
        configure(roots.project, [url])
        pin(roots.project, {"api-rules": url, "docs-rules": url, "security-rules": url})
        assert _checks(roots.project) == [
            _warning("api-rules", url, "Unmaintained."),
            _warning("security-rules", url, REASON),
        ]

    @pytest.mark.parametrize(
        ("listed", "pinned"),
        [(None, True), ([], True), (["missing"], False), (["missing"], None)],
        ids=["no-packs-key", "empty-index", "no-pin-with-an-index", "no-lock"],
    )
    def test_nothing_to_look_up_gives_no_check_and_runs_no_git(
        self,
        roots: ScopeRoots,
        tmp_path: Path,
        configure: Callable,
        pin: Callable,
        listed: Optional[List[str]],
        pinned: Optional[bool],
    ) -> None:
        missing = (tmp_path / "missing-index").as_uri()
        configure(roots.project, None if listed is None else [missing for _ in listed])
        if pinned is not None:
            pin(roots.project, {"security-rules": missing if pinned else None})
        assert _checks(roots.project) == []
        assert not (roots.project / PackIndexFile.TEMP_FOLDER).exists()

    def test_an_unsigned_index_is_one_warning_about_packs_index(
        self, roots: ScopeRoots, publish_index: Callable, configure: Callable, pin: Callable
    ) -> None:
        url = publish_index({"security-rules": REASON}, signing="none")
        configure(roots.project, [url])
        pin(roots.project, {"security-rules": url})
        _assert_index_warning(_checks(roots.project))

    def test_an_unreachable_index_is_one_warning_about_packs_index(
        self, roots: ScopeRoots, tmp_path: Path, configure: Callable, pin: Callable
    ) -> None:
        missing = (tmp_path / "missing-index").as_uri()
        configure(roots.project, [missing])
        pin(roots.project, {"security-rules": missing})
        _assert_index_warning(_checks(roots.project))

    def test_a_lock_that_cannot_be_read_is_one_warning_with_its_cause_and_action(
        self, roots: ScopeRoots, tmp_path: Path, configure: Callable
    ) -> None:
        configure(roots.project, [(tmp_path / "missing-index").as_uri()])
        PackLockFile().location(roots.project).write_text("- not a mapping\n", encoding="utf-8")
        with pytest.raises(SEPackSourceLockError) as raised:
            PackLockFile().read(roots.project)
        checks = _checks(roots.project)
        _assert_index_warning(checks)
        assert checks[0].detail == raised.value.cause
        assert checks[0].fix == raised.value.action

    @pytest.mark.parametrize("signing", ["trusted", "none"])
    def test_the_lock_the_store_and_harness_yaml_are_unchanged(
        self, roots: ScopeRoots, publish_index: Callable, configure: Callable, pin: Callable, signing: str
    ) -> None:
        url = publish_index({"security-rules": REASON}, signing=signing)
        harness = configure(roots.project, [url])
        pin(roots.project, {"security-rules": url})
        stored = roots.project / ".hscaffold" / "packs" / "rule" / "security-rules" / "rule.md"
        stored.parent.mkdir(parents=True)
        stored.write_text("# Rule\n", encoding="utf-8")
        files = [harness, PackLockFile().location(roots.project), stored]
        before = [path.read_bytes() for path in files]
        assert len(_checks(roots.project)) == 1
        assert [path.read_bytes() for path in files] == before
        assert [path.name for path in (roots.project / ".hscaffold").iterdir()] == ["packs"]
