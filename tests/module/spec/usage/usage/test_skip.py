from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.spec.usage.usage import UsageCheck
from tests.module.spec.usage.usage.helpers import UsageProject


class TestSkip:
    def test_a_project_with_no_use_case_page_is_not_asked(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.persona()
        project.entity()
        project.business_rule()
        check = UsageCheck()

        assert check.unused(project.tree()) == []
        assert check.questions(project.tree(), project.config()) == []

    @pytest.mark.parametrize("spec_id", ["U01", "E-F4-01"])
    def test_a_page_marked_out_of_scope_is_not_asked_about(self, tmp_path: Path, spec_id: str) -> None:
        project = UsageProject(tmp_path)
        project.persona()
        project.entity()
        project.use_case()
        project.readme(f"## 🚫 Out of scope\n\n- {spec_id}: later.")

        found = UsageCheck().questions(project.tree(), project.config())

        assert len(found) == 1
        assert not found[0].finding.startswith(f"{spec_id} ")

    def test_an_id_under_another_heading_of_a_readme_is_still_asked_about(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        persona = project.persona()
        project.use_case()
        project.readme("## 🎯 Scope\n\n- U01.\n\n## 🚫 Out of scope\n\n- Writing the code.")

        found = UsageCheck().questions(project.tree(), project.config())

        assert [finding.page for finding in found] == [persona]

    @pytest.mark.parametrize("body", ["See UC-F4-99.", "# 🧑 U09 A second item."])
    def test_a_page_whose_ids_check_fails_is_left_out_and_named(self, tmp_path: Path, body: str) -> None:
        project = UsageProject(tmp_path)
        broken = project.persona(1, "Buyer", body)
        sound = project.persona(2, "Seller")
        project.use_case()
        check = UsageCheck()

        found = check.questions(project.tree(), project.config())

        assert [finding.page for finding in found] == [sound]
        assert check.notices == [UsageCheck.SKIPPED_NOTICE.format(count=1, pages=broken)]

    def test_each_skipped_page_is_named_once_in_one_notice(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        buyer = project.persona(1, "Buyer", "See UC-F4-98.\n\nSee UC-F4-99.")
        invoice = project.entity(1, "Invoice", "See BR-F4-99.")
        project.use_case()
        check = UsageCheck()

        assert check.unused(project.tree()) == []

        assert len(check.notices) == 1
        assert check.notices[0].startswith("The usage check skipped 2 pages ")
        assert check.notices[0].count(buyer) == 1
        assert check.notices[0].count(invoice) == 1

    def test_no_page_skipped_gives_no_notice(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.persona()
        project.use_case()
        check = UsageCheck()

        check.questions(project.tree(), project.config())

        assert check.notices == []

    def test_the_notices_are_emptied_at_each_call(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.persona(1, "Buyer", "See UC-F4-99.")
        project.use_case()
        check = UsageCheck()
        check.questions(project.tree(), project.config())
        check.questions(project.tree(), project.config())
        assert len(check.notices) == 1
        project.persona(1, "Buyer")

        check.questions(project.tree(), project.config())

        assert check.notices == []
