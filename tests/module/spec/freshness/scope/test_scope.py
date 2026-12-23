from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional, Set

import pytest

from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.model.module.spec.screenshot.screenshot import Screenshot
from hscaffold.module.spec.exception import SESpecBaseUnreadable
from hscaffold.module.spec.freshness.exception import SESpecFreshnessOptionsInvalid
from hscaffold.module.spec.freshness.scope.scope import FreshnessScope

SCREENS = "docs/specs/02-functional/f06-pipeline/screens"
BOARD = f"{SCREENS}/s-f6-01-board.md"
DETAIL = f"{SCREENS}/s-f6-02-detail.md"
BROKEN = f"{SCREENS}/s-f6-03-broken.md"
PROBLEM = f"{BROKEN}:12: a row of the States table has no state"
BOARD_ENTITY = "docs/specs/02-functional/f06-pipeline/data/e-f6-01-invoice.md"
DETAIL_ENTITY = "docs/specs/02-functional/f06-pipeline/data/e-f6-02-client.md"
BOARD_PERSONA = "docs/specs/01-personas/u1-clerk.md"
OTHER_PERSONA = "docs/specs/01-personas/u2-manager.md"
BOARD_TOKENS = "docs/design/backoffice.yaml"
DETAIL_TOKENS = "docs/design/portal.yaml"
MOCKUPS = "docs/specs/04-ux/mockups/f06/states"
SHOTS = "docs/specs/04-ux/screenshots/f06"
BOARD_MOCKUP = f"{MOCKUPS}/s-f6-01-board-normal-desktop.html"
BOARD_SHOT = f"{SHOTS}/s-f6-01-board-normal-desktop-light.png"
DIGEST = "sha256:" + "0" * 64


class TestFreshnessScope:
    def _state(self, screen: str, page: str, links: List[str]) -> ScreenState:
        return ScreenState(
            screen=screen,
            owner="f06",
            state="normal",
            personas=["U1"],
            links=links,
            devices=["desktop"],
            page=page,
            line=3,
        )

    def _mockup(self, state: ScreenState, interface: str) -> Mockup:
        return Mockup(
            path=f"{MOCKUPS}/{state.stem}-normal-desktop.html",
            screen=state.screen,
            state=state.state,
            interface=interface,
            device="desktop",
            persona="U1",
            sources=DIGEST,
            generated_by="hscaffold",
        )

    def _shot(self, mockup: Mockup, state: ScreenState) -> Screenshot:
        return Screenshot(
            path=f"{SHOTS}/{state.stem}-normal-desktop-light.png",
            origin=CaptureOrigin.MOCK_UP,
            screen=mockup.screen,
            state=mockup.state,
            persona=mockup.persona,
            interface=mockup.interface,
            device=mockup.device,
            theme="light",
            mockup=mockup.path,
            sources=DIGEST,
        )

    def _pages(
        self,
        root: Path,
        screen: Optional[str] = None,
        changed: Optional[List[str]] = None,
        problems: Optional[List[str]] = None,
    ) -> Optional[Set[str]]:
        board = self._state("S-F6-01", BOARD, [BOARD_ENTITY, BOARD_PERSONA, OTHER_PERSONA])
        detail = self._state("S-F6-02", DETAIL, [DETAIL_ENTITY])
        items = [(self._mockup(board, "backoffice"), board), (self._mockup(detail, "portal"), detail)]
        shots = [self._shot(mockup, state) for mockup, state in items]
        interfaces = [
            InterfaceConfig.model_validate({"name": "backoffice", "kind": "web", "design-tokens": BOARD_TOKENS}),
            InterfaceConfig.model_validate({"name": "portal", "kind": "web", "design-tokens": DETAIL_TOKENS}),
        ]
        scope = FreshnessScope(
            root, screen=screen, changed=changed is not None, base=None if changed is None else "develop"
        )
        return scope.pages([board, detail], items, shots, interfaces, problems or [], changed)

    def _git(self, root: Path, *arguments: str) -> str:
        return asyncio.run(GitProcess().call(list(arguments), root)).strip()

    def _repository(self, tmp_path: Path) -> Path:
        root = tmp_path / "repository"
        root.mkdir()
        self._git(root, "init", "-b", "develop")
        self._git(root, "config", "user.name", "Tester")
        self._git(root, "config", "user.email", "tester@example.com")
        self._git(root, "config", "commit.gpgsign", "false")
        (root / "kept.txt").write_text("kept\n", encoding="utf-8")
        (root / "still.txt").write_text("still\n", encoding="utf-8")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-m", "base")
        return root

    def test_the_scope_keeps_what_it_is_given(self, tmp_path: Path) -> None:
        git = GitProcess()

        scope = FreshnessScope(tmp_path, screen="S-F6-01", changed=True, base="develop", git=git)

        assert scope.root == tmp_path
        assert scope.screen == "S-F6-01"
        assert scope.changed is True
        assert scope.base == "develop"
        assert scope.git is git

    def test_a_scope_without_a_git_process_makes_one(self, tmp_path: Path) -> None:
        assert isinstance(FreshnessScope(tmp_path).git, GitProcess)

    @pytest.mark.parametrize(("changed", "base"), [(True, None), (True, ""), (True, "   "), (False, "develop")])
    def test_changed_and_base_only_come_together(self, tmp_path: Path, changed: bool, base: Optional[str]) -> None:
        with pytest.raises(SESpecFreshnessOptionsInvalid):
            FreshnessScope(tmp_path, changed=changed, base=base).validate()

    @pytest.mark.parametrize(
        ("screen", "changed", "base"),
        [(None, False, None), ("S-F6-01", False, None), (None, True, "develop"), ("S-F6-01", True, "develop")],
    )
    def test_a_right_use_of_the_options_is_accepted(
        self, tmp_path: Path, screen: Optional[str], changed: bool, base: Optional[str]
    ) -> None:
        FreshnessScope(tmp_path, screen=screen, changed=changed, base=base).validate()

    @pytest.mark.parametrize(
        ("screen", "changed", "partial"),
        [(None, False, False), ("S-F6-01", False, True), (None, True, True), ("S-F6-01", True, True)],
    )
    def test_a_screen_or_a_change_makes_the_check_partial(
        self, tmp_path: Path, screen: Optional[str], changed: bool, partial: bool
    ) -> None:
        assert FreshnessScope(tmp_path, screen=screen, changed=changed).is_partial() is partial

    def test_the_whole_tree_is_checked_without_a_filter(self, tmp_path: Path) -> None:
        assert self._pages(tmp_path, problems=[PROBLEM]) is None

    @pytest.mark.parametrize("screen", ["S-F6-02", "s-f6-02"])
    def test_a_screen_selects_its_page_whatever_the_case(self, tmp_path: Path, screen: str) -> None:
        assert self._pages(tmp_path, screen=screen, problems=[PROBLEM]) == {DETAIL}

    def test_a_screen_selects_the_page_of_its_problem(self, tmp_path: Path) -> None:
        assert self._pages(tmp_path, screen="S-F6-03", problems=[PROBLEM]) == {BROKEN}

    @pytest.mark.parametrize("screen", ["S-F6-09", "S-F6-0", "board"])
    def test_an_unknown_screen_is_refused_and_named(self, tmp_path: Path, screen: str) -> None:
        with pytest.raises(SESpecFreshnessOptionsInvalid) as caught:
            self._pages(tmp_path, screen=screen, problems=[PROBLEM])

        assert screen in str(caught.value)

    @pytest.mark.parametrize("source", [BOARD, BOARD_ENTITY, BOARD_PERSONA, BOARD_TOKENS, BOARD_MOCKUP, BOARD_SHOT])
    def test_a_change_to_what_a_screen_comes_from_selects_only_its_page(self, tmp_path: Path, source: str) -> None:
        assert self._pages(tmp_path, changed=[source]) == {BOARD}

    def test_each_interface_has_its_own_design_tokens(self, tmp_path: Path) -> None:
        assert self._pages(tmp_path, changed=[DETAIL_TOKENS]) == {DETAIL}

    @pytest.mark.parametrize("changed", [[], ["src/app.py"], [OTHER_PERSONA]])
    def test_a_change_to_nothing_a_screen_comes_from_selects_no_page(self, tmp_path: Path, changed: List[str]) -> None:
        assert self._pages(tmp_path, changed=changed) == set()

    def test_a_changed_page_with_a_problem_is_selected(self, tmp_path: Path) -> None:
        assert self._pages(tmp_path, changed=[BROKEN], problems=[PROBLEM]) == {BROKEN}

    def test_an_unchanged_page_with_a_problem_is_left_out(self, tmp_path: Path) -> None:
        assert self._pages(tmp_path, changed=[DETAIL], problems=[PROBLEM]) == {DETAIL}

    def test_both_filters_give_their_intersection(self, tmp_path: Path) -> None:
        assert self._pages(tmp_path, screen="S-F6-01", changed=[BOARD_ENTITY, DETAIL_ENTITY]) == {BOARD}

    def test_a_screen_the_change_does_not_touch_selects_no_page(self, tmp_path: Path) -> None:
        assert self._pages(tmp_path, screen="S-F6-01", changed=[DETAIL_ENTITY]) == set()

    def test_no_changed_file_is_listed_without_the_change_filter(self, tmp_path: Path) -> None:
        assert asyncio.run(FreshnessScope(tmp_path).changed_files()) is None

    def test_the_files_changed_since_the_base_are_listed(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        self._git(root, "checkout", "-b", "feature")
        (root / "kept.txt").write_text("changed\n", encoding="utf-8")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-m", "change")
        (root / "new.txt").write_text("new\n", encoding="utf-8")

        files = asyncio.run(FreshnessScope(root, changed=True, base="develop").changed_files())

        assert files == ["kept.txt", "new.txt"]

    def test_an_unknown_base_is_refused_and_named(self, tmp_path: Path) -> None:
        root = self._repository(tmp_path)
        scope = FreshnessScope(root, changed=True, base="no-such-branch")

        with pytest.raises(SESpecBaseUnreadable) as caught:
            asyncio.run(scope.changed_files())

        assert "no-such-branch" in str(caught.value)
