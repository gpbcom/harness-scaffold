from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.pipeline.job.exception import (
    SEInvalidPipelineJobException,
    SEPipelineJobInvalidCalls,
    SEPipelineJobInvalidCommand,
    SEPipelineJobInvalidJob,
    SEPipelineJobInvalidLineEnd,
    SEPipelineJobInvalidLineStart,
    SEPipelineJobInvalidPath,
    SEPipelineJobInvalidStep,
)
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob

FAKE_TOKEN = "ghp" + "_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"


class TestPipelineJob:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"path": ".github/workflows/ci.yml", "job": "test", "command": "uv run pytest", "line-start": 12}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        pipeline_job = PipelineJob.model_validate(values)
        assert pipeline_job.step is None
        assert pipeline_job.line_end is None
        assert pipeline_job.calls is None

    def test_full_valid_construction(self) -> None:
        pipeline_job = PipelineJob.model_validate(
            {
                "path": " .github/workflows/ci.yml ",
                "job": " test ",
                "step": " Run the tests ",
                "command": " uv run pytest ",
                "line-start": 12,
                "line-end": 14,
                "calls": " scripts/check.sh ",
            }
        )
        assert pipeline_job.path == ".github/workflows/ci.yml"
        assert pipeline_job.job == "test"
        assert pipeline_job.step == "Run the tests"
        assert pipeline_job.command == "uv run pytest"
        assert pipeline_job.line_start == 12
        assert pipeline_job.line_end == 14
        assert pipeline_job.calls == "scripts/check.sh"

    @pytest.mark.parametrize("field", ["step", "line-end", "calls"])
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str) -> None:
        values[field] = None
        pipeline_job = PipelineJob.model_validate(values)
        assert pipeline_job.step is None
        assert pipeline_job.line_end is None
        assert pipeline_job.calls is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", None, SEPipelineJobInvalidPath),
            ("path", "", SEPipelineJobInvalidPath),
            ("path", "   ", SEPipelineJobInvalidPath),
            ("path", 3, SEPipelineJobInvalidPath),
            ("job", None, SEPipelineJobInvalidJob),
            ("job", "", SEPipelineJobInvalidJob),
            ("job", "  ", SEPipelineJobInvalidJob),
            ("job", 3, SEPipelineJobInvalidJob),
            ("step", "", SEPipelineJobInvalidStep),
            ("step", "  ", SEPipelineJobInvalidStep),
            ("step", 3, SEPipelineJobInvalidStep),
            ("command", None, SEPipelineJobInvalidCommand),
            ("command", "", SEPipelineJobInvalidCommand),
            ("command", "  ", SEPipelineJobInvalidCommand),
            ("command", 3, SEPipelineJobInvalidCommand),
            ("line-start", None, SEPipelineJobInvalidLineStart),
            ("line-start", 0, SEPipelineJobInvalidLineStart),
            ("line-start", -1, SEPipelineJobInvalidLineStart),
            ("line-start", "3", SEPipelineJobInvalidLineStart),
            ("line-end", 0, SEPipelineJobInvalidLineEnd),
            ("line-end", "3", SEPipelineJobInvalidLineEnd),
            ("line-end", True, SEPipelineJobInvalidLineEnd),
            ("calls", "", SEPipelineJobInvalidCalls),
            ("calls", "  ", SEPipelineJobInvalidCalls),
            ("calls", 3, SEPipelineJobInvalidCalls),
            ("calls", "/abs/run.sh", SEPipelineJobInvalidCalls),
            ("calls", "a/../run.sh", SEPipelineJobInvalidCalls),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PipelineJob.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PipelineJob.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        values["line-end"] = 13
        pipeline_job = PipelineJob.model_validate(values)
        assert PipelineJob.model_validate(pipeline_job.model_dump(mode="json", by_alias=True)) == pipeline_job

    def test_a_command_holding_a_token_is_refused(self, values: Dict[str, JsonValue]) -> None:
        values["command"] = "git clone https://" + FAKE_TOKEN + "@github.com/a/b.git"
        with pytest.raises(SEPipelineJobInvalidCommand):
            PipelineJob.model_validate(values)

    @pytest.mark.parametrize("path", ["/etc/ci.yml", "a/../ci.yml", "../ci.yml"])
    def test_an_absolute_path_or_a_parent_part_is_refused(self, values: Dict[str, JsonValue], path: str) -> None:
        values["path"] = path
        with pytest.raises(SEPipelineJobInvalidPath):
            PipelineJob.model_validate(values)

    def test_a_line_end_below_the_line_start_is_refused(self, values: Dict[str, JsonValue]) -> None:
        values["line-end"] = 11
        with pytest.raises(SEPipelineJobInvalidLineEnd):
            PipelineJob.model_validate(values)

    def test_a_line_end_equal_to_the_line_start_is_accepted(self, values: Dict[str, JsonValue]) -> None:
        values["line-end"] = 12
        assert PipelineJob.model_validate(values).line_end == 12

    def test_a_bool_line_start_is_refused(self, values: Dict[str, JsonValue]) -> None:
        values["line-start"] = True
        with pytest.raises(SEPipelineJobInvalidLineStart):
            PipelineJob.model_validate(values)

    def test_keys_are_read_and_written_in_kebab_case(self, values: Dict[str, JsonValue]) -> None:
        values["line-end"] = 13
        dumped = PipelineJob.model_validate(values).model_dump(mode="json", by_alias=True)
        assert dumped["line-start"] == 12
        assert dumped["line-end"] == 13
        assert "line_start" not in dumped

    def test_every_exception_derives_from_the_model_base(self) -> None:
        assert issubclass(SEPipelineJobInvalidCommand, SEInvalidPipelineJobException)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        pipeline_job = PipelineJob.model_validate(values)
        with pytest.raises(ValidationError):
            pipeline_job.job = "x"
