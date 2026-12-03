from __future__ import annotations

import pytest

from bootstrap_harness.layout.paths.retired_lines import RetiredLines


class TestRetiredLines:
    @pytest.mark.parametrize(
        "line",
        [
            "see backend/services/x for it",
            "the folder `backend/services`",
            "it lived in backend/services.",
            "backend/services/platform/Dockerfile",
        ],
    )
    def test_a_line_naming_the_retired_path_is_found(self, line: str) -> None:
        assert RetiredLines().names_retired(line) is True

    @pytest.mark.parametrize("line", ["backend/servicesx", "backend/platform", "nothing here", "backend/services_x"])
    def test_a_line_naming_another_path_is_not_found(self, line: str) -> None:
        assert RetiredLines().names_retired(line) is False

    @pytest.mark.parametrize(
        "line",
        [
            "moved from backend/services/<service>/ to backend/<service>/",
            "backend/services/devops becomes backend/devops",
        ],
    )
    def test_a_line_stating_the_move_is_recognised(self, line: str) -> None:
        assert RetiredLines().records_move(line) is True

    @pytest.mark.parametrize(
        "line",
        ["backend/services/devops only", "backend/devops only", "backend/services/devops and backend/platform"],
    )
    def test_a_line_not_stating_the_move_is_not_recognised(self, line: str) -> None:
        assert RetiredLines().records_move(line) is False

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("backend/services/platform/Dockerfile", "backend/platform/Dockerfile"),
            ("../../../backend/services/platform/openapi.json", "../../../backend/platform/openapi.json"),
            ("/backend/services/*", "/backend/*"),
            ("backend/services/<service>", "backend/<service>"),
            ("backend/services/{a,b}", "backend/{a,b}"),
        ],
    )
    def test_a_retired_path_is_rewritten(self, line: str, expected: str) -> None:
        assert RetiredLines().rewrite_line(line) == expected

    @pytest.mark.parametrize(
        "line",
        [
            "the folder `backend/services` is gone",
            "backend/services/devops is now backend/devops",
            "nothing to change",
        ],
    )
    def test_other_lines_are_left_unchanged(self, line: str) -> None:
        assert RetiredLines().rewrite_line(line) == line
