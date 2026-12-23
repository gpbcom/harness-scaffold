from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import pytest

from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.freshness.mockup.mockup import MockupFreshness
from hscaffold.module.spec.mockup.file.file import MockupFile
from hscaffold.module.spec.mockup.source.source import MockupSources


class TestMockupFreshness:
    PAGE: ClassVar[str] = "docs/screens/s-f6-01-list.md"
    INVOICE: ClassVar[str] = "docs/entities/e-f6-01-invoice.md"
    CONTACT: ClassVar[str] = "docs/entities/e-f6-02-contact.md"
    CLERK: ClassVar[str] = "docs/personas/u1-clerk.md"
    MANAGER: ClassVar[str] = "docs/personas/u2-manager.md"
    TOKENS: ClassVar[str] = "docs/design/tokens.json"
    HTML: ClassVar[str] = "<!DOCTYPE html>\n<html><head><title>List</title></head><body></body></html>\n"
    HINT: ClassVar[str] = "hscaffold spec gui mockups --screen S-F6-01"

    @staticmethod
    def a_root(tmp_path: Path) -> Path:
        cls = TestMockupFreshness
        for name in [cls.PAGE, cls.INVOICE, cls.CONTACT, cls.CLERK, cls.MANAGER, cls.TOKENS]:
            target = tmp_path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"content of {name}\n", encoding="utf-8")
        return tmp_path

    @staticmethod
    def a_state(name: str = "default", entity: Optional[str] = None) -> ScreenState:
        cls = TestMockupFreshness
        return ScreenState(
            screen="S-F6-01",
            owner="f06",
            state=name,
            personas=["U1", "U2"],
            entities=["E-F6-01"],
            links=[entity or cls.INVOICE, cls.CLERK, cls.MANAGER],
            devices=["desktop"],
            images="generated",
            page=cls.PAGE,
            line=3,
        )

    @staticmethod
    def an_interface(name: str = "backoffice") -> InterfaceConfig:
        return InterfaceConfig.model_validate(
            {"name": name, "kind": "web", "design-tokens": TestMockupFreshness.TOKENS}
        )

    @staticmethod
    def a_mockup(
        root: Path,
        state: ScreenState,
        persona: Optional[str] = "U1",
        tokens: Optional[str] = None,
        interface: str = "backoffice",
    ) -> Mockup:
        sources = MockupSources(root)
        return Mockup(
            path=f"docs/mockups/s-f6-01-{state.state}-desktop.html",
            screen=state.screen,
            state=state.state,
            interface=interface,
            device="desktop",
            persona=persona,
            sources=sources.fingerprint(sources.paths(state, persona, tokens)),
            generated_by="hscaffold 1.2.3",
        )

    @staticmethod
    def write(root: Path, mockup: Mockup, html: str) -> None:
        target = root / mockup.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")

    @staticmethod
    def draw(root: Path, mockup: Mockup, skeleton: bool = False) -> None:
        cls = TestMockupFreshness
        html = MockupFile().stamp(cls.HTML, mockup.sources, mockup.generated_by, skeleton=skeleton)
        cls.write(root, mockup, html)

    @staticmethod
    def a_finding(mockup: Mockup, problem: FreshnessProblem, message: str) -> FreshnessFinding:
        return FreshnessFinding(
            status=FreshnessStatus.FAIL,
            check=FreshnessCheck.MOCKUP,
            problem=problem,
            screen=mockup.screen,
            state=mockup.state,
            persona=mockup.persona,
            device=mockup.device,
            path=mockup.path,
            message=message,
            hint=TestMockupFreshness.HINT,
        )

    @staticmethod
    def a_stale_finding(mockup: Mockup, sources: List[str]) -> FreshnessFinding:
        message = f"The mock-up {mockup.path} is stale: one of its sources changed ({', '.join(sources)})."
        return TestMockupFreshness.a_finding(mockup, FreshnessProblem.STALE, message)

    @staticmethod
    def snapshot(root: Path) -> Dict[str, Optional[Tuple[bytes, int]]]:
        return {
            path.relative_to(root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns) if path.is_file() else None
            for path in root.rglob("*")
        }

    def test_the_hint_is_the_command_that_draws_the_mock_ups_of_the_screen(self) -> None:
        assert MockupFreshness.HINT == "hscaffold spec gui mockups --screen {screen}"

    def test_a_missing_mock_up_is_one_failure_naming_its_screen_state_device_and_path(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        state = self.a_state()
        mockup = self.a_mockup(root, state)
        findings = MockupFreshness(root).judge([(mockup, state)], [self.an_interface()])
        assert findings == [self.a_finding(mockup, FreshnessProblem.MISSING, f"The mock-up {mockup.path} is missing.")]

    def test_a_folder_at_the_path_of_a_mock_up_is_a_missing_mock_up(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        state = self.a_state()
        mockup = self.a_mockup(root, state)
        (root / mockup.path).mkdir(parents=True)
        findings = MockupFreshness(root).judge([(mockup, state)], [self.an_interface()])
        assert [finding.problem for finding in findings] == [FreshnessProblem.MISSING]

    @pytest.mark.parametrize(
        "html",
        [
            MockupFile().stamp(HTML, "sha256:" + "0" * 64, "hscaffold 1.2.3"),
            HTML,
        ],
        ids=["a-different-stamp", "no-stamp"],
    )
    def test_a_mock_up_without_the_fingerprint_of_its_sources_is_stale(self, tmp_path: Path, html: str) -> None:
        root = self.a_root(tmp_path)
        state = self.a_state()
        mockup = self.a_mockup(root, state, tokens=self.TOKENS)
        self.write(root, mockup, html)
        findings = MockupFreshness(root).judge([(mockup, state)], [self.an_interface()])
        assert findings == [self.a_stale_finding(mockup, [self.TOKENS, self.INVOICE, self.CLERK, self.PAGE])]

    @pytest.mark.parametrize("name", ["another-interface", "Backoffice"])
    def test_the_tokens_are_left_out_when_no_interface_has_the_name_of_the_mock_up(
        self, tmp_path: Path, name: str
    ) -> None:
        root = self.a_root(tmp_path)
        state = self.a_state()
        mockup = self.a_mockup(root, state)
        self.write(root, mockup, self.HTML)
        findings = MockupFreshness(root).judge([(mockup, state)], [self.an_interface(name)])
        assert findings == [self.a_stale_finding(mockup, [self.INVOICE, self.CLERK, self.PAGE])]

    def test_a_mock_up_of_no_persona_names_every_persona_page(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        state = self.a_state()
        mockup = self.a_mockup(root, state, persona=None)
        self.write(root, mockup, self.HTML)
        findings = MockupFreshness(root).judge([(mockup, state)], [])
        assert findings == [self.a_stale_finding(mockup, [self.INVOICE, self.CLERK, self.MANAGER, self.PAGE])]

    def test_a_changed_entity_page_makes_stale_only_the_mock_ups_of_the_states_that_link_it(
        self, tmp_path: Path
    ) -> None:
        root = self.a_root(tmp_path)
        invoices = self.a_state("default", self.INVOICE)
        contacts = self.a_state("empty", self.CONTACT)
        for state in [invoices, contacts]:
            self.draw(root, self.a_mockup(root, state, tokens=self.TOKENS))
        (root / self.INVOICE).write_text("a new field\n", encoding="utf-8")
        items = [(self.a_mockup(root, state, tokens=self.TOKENS), state) for state in [invoices, contacts]]
        findings = MockupFreshness(root).judge(items, [self.an_interface()])
        assert findings == [self.a_stale_finding(items[0][0], [self.TOKENS, self.INVOICE, self.CLERK, self.PAGE])]
        assert self.INVOICE in findings[0].message

    def test_the_findings_follow_the_order_of_the_mock_ups(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        states = [self.a_state(name) for name in ["normal", "empty", "error"]]
        items = [(self.a_mockup(root, state), state) for state in states]
        self.write(root, items[1][0], self.HTML)
        findings = MockupFreshness(root).judge(items, [self.an_interface()])
        assert [(finding.state, finding.problem) for finding in findings] == [
            ("normal", FreshnessProblem.MISSING),
            ("empty", FreshnessProblem.STALE),
            ("error", FreshnessProblem.MISSING),
        ]

    @pytest.mark.parametrize("skeleton", [False, True], ids=["a-drawn-mock-up", "a-skeleton"])
    def test_a_fresh_mock_up_gives_no_finding(self, tmp_path: Path, skeleton: bool) -> None:
        root = self.a_root(tmp_path)
        state = self.a_state()
        mockup = self.a_mockup(root, state, tokens=self.TOKENS)
        self.draw(root, mockup, skeleton=skeleton)
        assert MockupFile().is_skeleton(root / mockup.path) is skeleton
        assert MockupFreshness(root).judge([(mockup, state)], [self.an_interface()]) == []

    def test_judging_writes_nothing(self, tmp_path: Path) -> None:
        root = self.a_root(tmp_path)
        states = [self.a_state(name) for name in ["normal", "empty", "error"]]
        items = [(self.a_mockup(root, state), state) for state in states]
        self.draw(root, items[0][0])
        self.write(root, items[1][0], self.HTML)
        before = self.snapshot(root)
        MockupFreshness(root).judge(items, [self.an_interface()])
        assert self.snapshot(root) == before
