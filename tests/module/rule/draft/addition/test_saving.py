from __future__ import annotations

import json
from asyncio import run
from pathlib import Path

import pytest
from pydantic import JsonValue

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.draft.exception import SERuleDraftUnreadableError
from hscaffold.module.rule.exception import SERulePageExistsError, SERuleStatementTooLongError
from tests.module.rule.draft.addition.helpers import (
    BROKEN_PATH,
    CLEAN_PATH,
    INDEX,
    PAGES,
    REGISTRY,
    RULE_ID,
    SAVED,
    STATEMENT,
    TITLE,
    add,
    dig,
    draft_file,
    flat,
    items,
    pattern_enforcer,
    project,
    read_yaml,
    snapshot,
)


class TestRuleAdditionSaving:
    def _registry(self, root: Path) -> JsonValue:
        return dig(json.loads((root / REGISTRY).read_text(encoding="utf-8")), "rules")

    @pytest.mark.parametrize(("assume_yes", "answers"), [(True, ""), (False, "yes\n"), (False, "y\n")])
    def test_an_approved_rule_writes_its_six_files(self, tmp_path: Path, assume_yes: bool, answers: str) -> None:
        root = project(tmp_path)
        code, output = add(root, draft_file(tmp_path), assume_yes=assume_yes, answers=answers)
        assert code == ExitCode.SUCCESS, output
        for relative in SAVED:
            assert root.joinpath(*relative.split("/")).is_file(), relative
        assert (root / BROKEN_PATH).read_text(encoding="utf-8") == "value = 'forbidden'\n"
        assert (root / CLEAN_PATH).read_text(encoding="utf-8") == "value = 'allowed'\n"
        page = (root / PAGES / f"{RULE_ID}.md").read_text(encoding="utf-8")
        assert f"{RULE_ID}: {TITLE}" in page
        assert STATEMENT in page
        index = (root / INDEX).read_text(encoding="utf-8")
        assert f"[**{RULE_ID}**]" in index
        assert STATEMENT in index

    def test_the_saved_rule_checks_and_names_its_next_step(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        code, output = add(root, draft_file(tmp_path), assume_yes=True)
        assert code == ExitCode.SUCCESS
        assert f"Saved {RULE_ID}: {TITLE}." in flat(output)
        assert "hscaffold upgrade" in flat(output)
        assert run(RuleCheck(root).check()) == ExitCode.SUCCESS

    def test_the_registry_and_the_rule_file_hold_the_enforcer(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        add(root, draft_file(tmp_path), assume_yes=True)
        registered = dig(self._registry(root), RULE_ID)
        assert dig(registered, 0, "kind") == "pattern"
        assert dig(registered, 0, "what") == "Refuses the forbidden word."
        assert dig(registered, 0, "pattern", "expression") == "forbidden"
        definition = read_yaml(root, f"{PAGES}/{RULE_ID}.yaml")
        assert dig(definition, "id") == RULE_ID
        assert dig(definition, "enforcers", 0, "kind") == "pattern"
        assert dig(definition, "enforcers", 0, "pattern", "expression") == "forbidden"
        broken = dig(definition, "examples", "broken")
        clean = dig(definition, "examples", "clean")
        assert isinstance(broken, str)
        assert isinstance(clean, str)
        assert broken.endswith(f"broken/{BROKEN_PATH.rsplit('/', 1)[1]}")
        assert clean.endswith(f"clean/{CLEAN_PATH.rsplit('/', 1)[1]}")

    def test_two_pattern_enforcers_are_both_registered(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        enforcers = items(
            pattern_enforcer("Refuses the first word.", "forbidden"),
            pattern_enforcer("Refuses the second word.", "forb[a-z]+"),
        )
        code, output = add(root, draft_file(tmp_path, enforcers=enforcers), assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        registered = dig(self._registry(root), RULE_ID)
        assert dig(registered, 0, "what") == "Refuses the first word."
        assert dig(registered, 1, "what") == "Refuses the second word."
        assert dig(registered, 0, "pattern", "expression") == "forbidden"
        assert dig(registered, 1, "pattern", "expression") == "forb[a-z]+"
        definition = read_yaml(root, f"{PAGES}/{RULE_ID}.yaml")
        assert dig(definition, "enforcers", 0, "what") == "Refuses the first word."
        assert dig(definition, "enforcers", 1, "what") == "Refuses the second word."
        assert run(RuleCheck(root).check()) == ExitCode.SUCCESS

    def test_a_second_draft_gets_the_next_id_and_leaves_the_first_rule(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        add(root, draft_file(tmp_path), assume_yes=True)
        first = {
            relative: (root / relative).read_bytes()
            for relative in (f"{PAGES}/{RULE_ID}.md", f"{PAGES}/{RULE_ID}.yaml", BROKEN_PATH, CLEAN_PATH)
        }
        first_index = (root / INDEX).read_text(encoding="utf-8")
        second = draft_file(tmp_path, title="No other word", statement="Never write the other word.")
        code, output = add(root, second, assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        assert (root / PAGES / "RULE-2.md").is_file()
        assert (root / PAGES / "RULE-2.yaml").is_file()
        assert {relative: (root / relative).read_bytes() for relative in first} == first
        index = (root / INDEX).read_text(encoding="utf-8")
        assert index.startswith(first_index)
        assert "[**RULE-2**]" in index
        registry = self._registry(root)
        assert isinstance(registry, dict)
        assert sorted(registry) == [RULE_ID, "RULE-2"]
        assert run(RuleCheck(root).check()) == ExitCode.SUCCESS

    @pytest.mark.parametrize(
        "existing",
        [
            f"{PAGES}/{RULE_ID}.md",
            f"{PAGES}/{RULE_ID}.yaml",
            f"{PAGES}/examples/{RULE_ID}/broken/old.py",
            f"{PAGES}/examples/{RULE_ID}/clean/old.py",
        ],
    )
    def test_an_existing_file_of_the_next_id_is_refused_and_kept(self, tmp_path: Path, existing: str) -> None:
        root = project(tmp_path, {existing: "Mine.\n"})
        before = snapshot(root)
        with pytest.raises(SERulePageExistsError):
            add(root, draft_file(tmp_path), assume_yes=True)
        assert snapshot(root) == before

    def test_a_statement_over_the_line_limit_is_refused(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        statement = "One.\nTwo.\nThree.\nFour."
        with pytest.raises(SERuleStatementTooLongError):
            add(root, draft_file(tmp_path, statement=statement), assume_yes=True)
        assert snapshot(root) == before

    def test_a_missing_draft_is_refused(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        with pytest.raises(SERuleDraftUnreadableError):
            add(root, tmp_path / "outside" / "not-there.yaml", assume_yes=True)
        assert snapshot(root) == before

    def test_a_write_that_fails_leaves_the_project_as_it_was(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        (root / REGISTRY).mkdir(parents=True)
        before = snapshot(root)
        with pytest.raises((SEError, OSError)):
            add(root, draft_file(tmp_path), assume_yes=True)
        assert snapshot(root) == before
