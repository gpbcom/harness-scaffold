from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.approval.exception import SEApprovalUnreadable
from hscaffold.module.ticket.approval.file.file import ApprovalFile
from tests.module.ticket.approval.guard.helpers import HASH, PEOPLE, a_config, a_guard, a_record


class TestCovering:
    @pytest.fixture
    def config(self, root: Path) -> HarnessConfig:
        return a_config(root)

    @pytest.fixture
    def solo_config(self, root: Path) -> HarnessConfig:
        return a_config(root, team=False)

    def test_a_record_of_ana_covers_its_own_kind_subject_and_hash(
        self, root: Path, folder: Path, config: HarnessConfig
    ) -> None:
        record = a_record()
        ApprovalFile(folder).append(record)
        assert a_guard(root, "ana", config).covering(ApprovalKind.PLAN, "T6.11", HASH, folder) == record

    @pytest.mark.parametrize(
        ("kind", "subject", "subject_hash"),
        [
            (ApprovalKind.PUSH, "T6.11", HASH),
            (ApprovalKind.PLAN, "T6.12", HASH),
            (ApprovalKind.PLAN, "T6.11", "sha256:" + "cd" * 32),
        ],
    )
    def test_a_record_covers_nothing_else(
        self, root: Path, folder: Path, config: HarnessConfig, kind: ApprovalKind, subject: str, subject_hash: str
    ) -> None:
        ApprovalFile(folder).append(a_record())
        assert a_guard(root, "ana", config).covering(kind, subject, subject_hash, folder) is None

    def test_a_record_of_a_person_who_left_the_team_covers_nothing(self, root: Path, folder: Path) -> None:
        ApprovalFile(folder).append(a_record())
        people = [{**person, "active": False} if person["id"] == "ana" else person for person in PEOPLE]
        guard = a_guard(root, "rita", a_config(root, people=people))
        assert guard.covering(ApprovalKind.PLAN, "T6.11", HASH, folder) is None

    def test_a_record_of_a_person_who_no_longer_holds_the_role_covers_nothing(self, root: Path, folder: Path) -> None:
        ApprovalFile(folder).append(a_record())
        people: List[Dict[str, JsonValue]] = [
            {**person, "roles": ["developer"]} if person["id"] == "ana" else person for person in PEOPLE
        ]
        guard = a_guard(root, "rita", a_config(root, people=people))
        assert guard.covering(ApprovalKind.PLAN, "T6.11", HASH, folder) is None

    def test_an_invalid_file_is_unreadable(self, root: Path, folder: Path, config: HarnessConfig) -> None:
        (folder / "approvals.json").write_text("{not json", encoding="utf-8")
        with pytest.raises(SEApprovalUnreadable):
            a_guard(root, "ana", config).covering(ApprovalKind.PLAN, "T6.11", HASH, folder)

    def test_without_a_team_nothing_is_covered(self, root: Path, folder: Path, solo_config: HarnessConfig) -> None:
        ApprovalFile(folder).append(a_record())
        assert a_guard(root, "ana", solo_config).covering(ApprovalKind.PLAN, "T6.11", HASH, folder) is None

    @pytest.mark.parametrize(
        ("kind", "roles"),
        [(ApprovalKind.PLAN, ["lead"]), (ApprovalKind.PUSH, ["lead"]), (ApprovalKind.RELEASE, ["release-manager"])],
    )
    def test_roles_are_those_the_team_names_for_the_kind(
        self, root: Path, config: HarnessConfig, kind: ApprovalKind, roles: List[str]
    ) -> None:
        assert a_guard(root, "ana", config).roles(kind) == roles

    def test_roles_are_empty_without_a_team(self, root: Path, solo_config: HarnessConfig) -> None:
        assert a_guard(root, "ana", solo_config).roles(ApprovalKind.PLAN) == []

    def test_holders_map_each_role_to_the_active_people_who_hold_it(self, root: Path, config: HarnessConfig) -> None:
        guard = a_guard(root, "ana", config)
        assert [(one.role, one.people) for one in guard.holders(ApprovalKind.PLAN)] == [("lead", ["ana"])]
        assert [(one.role, one.people) for one in guard.holders(ApprovalKind.RELEASE)] == [
            ("release-manager", ["rita"])
        ]

    def test_holders_leave_out_a_person_who_left(self, root: Path) -> None:
        people = [{**person, "active": False} if person["id"] == "ana" else person for person in PEOPLE]
        holders = a_guard(root, "rita", a_config(root, people=people)).holders(ApprovalKind.PLAN)
        assert [(one.role, one.people) for one in holders] == [("lead", [])]

    def test_holders_follow_the_order_of_the_roles_and_of_the_team(self, root: Path) -> None:
        zed: Dict[str, JsonValue] = {"id": "zed", "name": "Zed Ray", "git-account": "zed-ray", "roles": ["developer"]}
        approvers: Dict[str, JsonValue] = {
            "plan": ["lead", "developer"],
            "push": ["lead"],
            "release": ["release-manager"],
        }
        guard = a_guard(root, "ana", a_config(root, people=[zed, *PEOPLE], approvers=approvers))
        assert [one.role for one in guard.holders(ApprovalKind.PLAN)] == guard.roles(ApprovalKind.PLAN)
        assert [(one.role, one.people) for one in guard.holders(ApprovalKind.PLAN)] == [
            ("lead", ["ana"]),
            ("developer", ["zed", "ben"]),
        ]

    def test_holders_are_empty_without_a_team(self, root: Path, solo_config: HarnessConfig) -> None:
        assert a_guard(root, "ana", solo_config).holders(ApprovalKind.PLAN) == []
