from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.weakening.helpers import a_repository, commit_changes, git, load_weakening, write

PYTEST_BASE = "def test_a():\n    x = compute()\n    assert x == 1\n    assert x > 0\n"


class TestWeakening:
    def test_a_removed_assert_is_found_with_its_file_and_line(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"tests/test_a.py": PYTEST_BASE})
        head = commit_changes(tmp_path, {"tests/test_a.py": "def test_a():\n    x = compute()\n    assert x == 1\n"})
        found = load_weakening().find(tmp_path, base, head)
        assert len(found) == 1
        assert found[0]["file"] == "tests/test_a.py"
        assert found[0]["line"] == 4
        assert found[0]["kind"] == "removed_assertion"
        assert "assert x > 0" in str(found[0]["text"])

    def test_an_assertion_moved_but_kept_is_not_a_weakening(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"tests/test_a.py": PYTEST_BASE})
        moved = "def test_a():\n    x = compute()\n    assert x > 0\n    assert x == 1\n"
        head = commit_changes(tmp_path, {"tests/test_a.py": moved})
        assert load_weakening().find(tmp_path, base, head) == []

    @pytest.mark.parametrize(
        ("path", "plain", "added"),
        [
            (
                "tests/test_a.py",
                "def test_a():\n    assert 1 == 1\n",
                "@pytest.mark.skip(reason='later')\ndef test_a():\n    assert 1 == 1\n",
            ),
            (
                "tests/test_a.py",
                "def test_a():\n    assert 1 == 1\n",
                "@pytest.mark.xfail\ndef test_a():\n    assert 1 == 1\n",
            ),
            (
                "tests/test_a.py",
                "def test_a():\n    assert 1 == 1\n",
                "def test_a():\n    pytest.skip('no')\n    assert 1 == 1\n",
            ),
            (
                "e2e/a.spec.ts",
                "test('a', async () => {\n  expect(1).toBe(1)\n})\n",
                "test.skip('a', async () => {\n  expect(1).toBe(1)\n})\n",
            ),
            (
                "e2e/a.spec.ts",
                "test('a', async () => {\n  expect(1).toBe(1)\n})\n",
                "test.fixme('a', async () => {\n  expect(1).toBe(1)\n})\n",
            ),
            (
                "src/a.test.ts",
                "it('a', () => {\n  expect(1).toBe(1)\n})\n",
                "it.skip('a', () => {\n  expect(1).toBe(1)\n})\n",
            ),
            (
                "src/a.test.ts",
                "describe('a', () => {\n  expect(1).toBe(1)\n})\n",
                "describe.skip('a', () => {\n  expect(1).toBe(1)\n})\n",
            ),
        ],
    )
    def test_an_added_skip_marker_is_found(self, tmp_path: Path, path: str, plain: str, added: str) -> None:
        base = a_repository(tmp_path, {path: plain})
        head = commit_changes(tmp_path, {path: added})
        found = load_weakening().find(tmp_path, base, head)
        assert [item["kind"] for item in found] == ["skipped_test"]
        assert found[0]["file"] == path

    def test_a_changed_expected_value_is_a_changed_assertion(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"tests/test_a.py": PYTEST_BASE})
        head = commit_changes(tmp_path, {"tests/test_a.py": PYTEST_BASE.replace("== 1", ">= 0")})
        found = load_weakening().find(tmp_path, base, head)
        assert [item["kind"] for item in found] == ["changed_assertion"]
        assert found[0]["line"] == 3

    def test_a_deleted_test_file_yields_its_assertions(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"tests/test_a.py": PYTEST_BASE, "src/a.py": "x = 1\n"})
        git(tmp_path, "rm", "-q", "tests/test_a.py")
        git(tmp_path, "commit", "-m", "delete")
        head = git(tmp_path, "rev-parse", "HEAD")
        found = load_weakening().find(tmp_path, base, head)
        assert [item["kind"] for item in found] == ["removed_assertion", "removed_assertion"]
        assert {item["file"] for item in found} == {"tests/test_a.py"}

    def test_an_added_test_yields_nothing(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"tests/test_a.py": PYTEST_BASE})
        extra = PYTEST_BASE + "\n\ndef test_b():\n    assert 2 == 2\n"
        head = commit_changes(tmp_path, {"tests/test_a.py": extra, "tests/test_b.py": "def test_c():\n    assert 3\n"})
        assert load_weakening().find(tmp_path, base, head) == []

    def test_a_source_only_change_yields_nothing(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"src/a.py": "assert True\nvalue = 1\n"})
        head = commit_changes(tmp_path, {"src/a.py": "value = 2\n"})
        assert load_weakening().find(tmp_path, base, head) == []

    def test_a_missing_head_sees_an_uncommitted_edit(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"tests/test_a.py": PYTEST_BASE})
        write(tmp_path, {"tests/test_a.py": "def test_a():\n    x = compute()\n    assert x == 1\n"})
        found = load_weakening().find(tmp_path, base, None)
        assert [item["kind"] for item in found] == ["removed_assertion"]

    def test_a_missing_head_sees_an_untracked_skipped_test(self, tmp_path: Path) -> None:
        base = a_repository(tmp_path, {"src/a.py": "x = 1\n"})
        write(tmp_path, {"tests/test_new.py": "import pytest\n\n\n@pytest.mark.skip\ndef test_n():\n    assert 1\n"})
        found = load_weakening().find(tmp_path, base, None)
        assert [item["kind"] for item in found] == ["skipped_test"]

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("tests/anything.py", True),
            ("backend/x/tests/helpers.py", True),
            ("frontend/backoffice/e2e/login.ts", True),
            ("pkg/test_orders.py", True),
            ("pkg/orders_test.py", True),
            ("web/a.spec.ts", True),
            ("web/a.spec.js", True),
            ("web/a.test.ts", True),
            ("web/a.test.js", True),
            ("backend/x/src/orders.py", False),
            ("pkg/contest.py", False),
            ("web/a.ts", False),
            ("README.md", False),
        ],
    )
    def test_is_test_file_cases(self, path: str, expected: bool) -> None:
        assert load_weakening().is_test_file(path) is expected
