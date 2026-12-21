from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.mockup.render.exception import (
    SEInvalidMockupRenderException,
    SEMockupRenderInvalidBlockedRequests,
    SEMockupRenderInvalidConsoleErrors,
    SEMockupRenderInvalidFailedRequests,
    SEMockupRenderInvalidPath,
)
from hscaffold.model.module.spec.mockup.render.render import MockupRender

VALID: Dict[str, JsonValue] = {
    "path": "docs/specs/mockups/customer-list.html",
    "console_errors": ["Uncaught TypeError"],
    "failed_requests": ["GET https://example.com/a.css"],
    "blocked_requests": ["GET https://cdn.example.net/x.js"],
}


def a_render(**changes: JsonValue) -> MockupRender:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return MockupRender.model_validate(data)


class TestMockupRender:
    def test_defaults(self) -> None:
        render = MockupRender.model_validate({"path": "a.html"})

        assert render.path == "a.html"
        assert render.console_errors == []
        assert render.failed_requests == []
        assert render.blocked_requests == []

    def test_a_path_is_required(self) -> None:
        with pytest.raises(ValidationError):
            MockupRender.model_validate({})

    def test_full_valid_construction(self) -> None:
        render = MockupRender(
            path="a.html",
            console_errors=["boom"],
            failed_requests=["GET /x"],
            blocked_requests=["GET /y"],
        )

        assert render.path == "a.html"
        assert render.console_errors == ["boom"]
        assert render.failed_requests == ["GET /x"]
        assert render.blocked_requests == ["GET /y"]

    @pytest.mark.parametrize("field", ["console_errors", "failed_requests", "blocked_requests"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(a_render(**{field: None}), field) == []

    def test_none_is_refused_for_the_path(self) -> None:
        with pytest.raises(SEInvalidMockupRenderException):
            a_render(path=None)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEMockupRenderInvalidPath),
            ("path", "   ", SEMockupRenderInvalidPath),
            ("path", 3, SEMockupRenderInvalidPath),
            ("console_errors", [""], SEMockupRenderInvalidConsoleErrors),
            ("console_errors", ["   "], SEMockupRenderInvalidConsoleErrors),
            ("console_errors", [3], SEMockupRenderInvalidConsoleErrors),
            ("console_errors", "boom", SEMockupRenderInvalidConsoleErrors),
            ("failed_requests", [""], SEMockupRenderInvalidFailedRequests),
            ("failed_requests", ["   "], SEMockupRenderInvalidFailedRequests),
            ("failed_requests", [3], SEMockupRenderInvalidFailedRequests),
            ("failed_requests", "GET /x", SEMockupRenderInvalidFailedRequests),
            ("blocked_requests", [""], SEMockupRenderInvalidBlockedRequests),
            ("blocked_requests", ["   "], SEMockupRenderInvalidBlockedRequests),
            ("blocked_requests", [3], SEMockupRenderInvalidBlockedRequests),
            ("blocked_requests", "GET /y", SEMockupRenderInvalidBlockedRequests),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_render(**{field: bad})

    def test_texts_are_stripped(self) -> None:
        render = a_render(
            path=" a.html ", console_errors=["  boom  "], failed_requests=[" f "], blocked_requests=[" b "]
        )

        assert render.path == "a.html"
        assert render.console_errors == ["boom"]
        assert render.failed_requests == ["f"]
        assert render.blocked_requests == ["b"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_render(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_render().path = "b.html"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEMockupRenderInvalidBlockedRequests,
            SEMockupRenderInvalidConsoleErrors,
            SEMockupRenderInvalidFailedRequests,
            SEMockupRenderInvalidPath,
        ):
            assert issubclass(exception, SEInvalidMockupRenderException)
        assert issubclass(SEInvalidMockupRenderException, SEInvalidModelException)

    def test_a_render_with_no_problem_is_clean(self) -> None:
        assert MockupRender.model_validate({"path": "a.html"}).is_clean is True

    @pytest.mark.parametrize("field", ["console_errors", "failed_requests", "blocked_requests"])
    def test_a_render_with_one_problem_is_not_clean(self, field: str) -> None:
        values: List[str] = ["problem"]

        assert MockupRender.model_validate({"path": "a.html", field: values}).is_clean is False

    def test_round_trip(self) -> None:
        render = a_render()

        assert MockupRender.model_validate(render.model_dump()) == render
        assert MockupRender.model_validate_json(render.model_dump_json()) == render
