from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Callable, Dict, Union

import pytest

from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.interviews.records.record import InterviewRecord
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.setup.interviews.answers.interview_answer_recorder import AnswerRecorder
from hscaffold.modules.setup.interviews.exceptions import SEInterviewOptionsConflict
from hscaffold.modules.setup.interviews.interview import Interview
from hscaffold.modules.setup.interviews.records.interview_record_file import InterviewRecordFile
from tests.lifecycle.tty import TtyProbe
from tests.setup.interviews.interview.conftest import TODAY
from tests.setup.interviews.sample_source import SampleQuestionSource

RECORD = "docs/INTERVIEW.md"


class TestInterviewDispatch:
    def _files(self, folder: Path) -> Dict[str, str]:
        return {
            str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*"))
            if path.is_file()
        }

    def _record(self, source: SampleQuestionSource, settled: bool) -> InterviewRecord:
        recorder = AnswerRecorder()
        record = recorder.begin("acme-api", source.catalogue_version(), "claude-code", TODAY, source.topics())
        if not settled:
            return record
        first, second, third = (source.questions(topic.id)[0] for topic in source.topics())
        record = recorder.leave_open(record, first, "waiting for the budget", "ana", TODAY)
        record = recorder.choose(record, second, "python", "ana", TODAY)
        return recorder.not_applicable(record, third, "no Git host needed", "ana", TODAY)

    def _write(self, roots: ScopeRoots, source: SampleQuestionSource, settled: bool = True) -> Path:
        target = roots.project / RECORD
        target.parent.mkdir(parents=True, exist_ok=True)
        InterviewRecordFile().write(target, self._record(source, settled))
        return target

    @pytest.mark.parametrize(
        "options",
        [
            {"report": True, "resume": True},
            {"report": True, "review": True},
            {"resume": True, "review": True},
            {"report": True, "topic": "TT-01"},
            {"resume": True, "topic": "TT-01"},
            {"review": True, "topic": "TT-01"},
            {"report": True, "resume": True, "review": True, "topic": "TT-01"},
        ],
    )
    def test_two_modes_at_once_are_refused_and_nothing_is_touched(
        self,
        roots: ScopeRoots,
        source: SampleQuestionSource,
        build: Callable[..., Interview],
        options: Dict[str, Union[bool, str]],
    ) -> None:
        self._write(roots, source)
        before = self._files(roots.project)
        with pytest.raises(SEInterviewOptionsConflict) as raised:
            build().dispatch(
                report=bool(options.get("report", False)),
                resume=bool(options.get("resume", False)),
                review=bool(options.get("review", False)),
                topic=str(options["topic"]) if "topic" in options else None,
            )
        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert self._files(roots.project) == before
        assert self._files(roots.home) == {}

    def test_no_mode_starts_the_interview_as_before(
        self,
        roots: ScopeRoots,
        probe: TtyProbe,
        write_config: Callable[..., None],
        build: Callable[..., Interview],
    ) -> None:
        write_config()
        assert build().dispatch() == ExitCode.SUCCESS
        assert (roots.project / RECORD).is_file()
        assert Interview.RECORD_CREATED.format(path=RECORD) in probe.output.getvalue()

    @pytest.mark.parametrize(("settled", "expected"), [(True, ExitCode.SUCCESS), (False, ExitCode.FAILURE)])
    def test_the_report_returns_the_exit_code_of_the_check_without_a_terminal(
        self,
        roots: ScopeRoots,
        probe: TtyProbe,
        source: SampleQuestionSource,
        build: Callable[..., Interview],
        settled: bool,
        expected: ExitCode,
    ) -> None:
        self._write(roots, source, settled)
        probe.interactive = False
        before = self._files(roots.project)
        assert build().dispatch(report=True) == expected
        assert self._files(roots.project) == before

    @pytest.mark.parametrize("mode", [{"resume": True}, {"review": True}])
    def test_resume_and_review_leave_the_record_unchanged_when_nothing_is_answered(
        self,
        roots: ScopeRoots,
        source: SampleQuestionSource,
        build: Callable[..., Interview],
        mode: Dict[str, bool],
    ) -> None:
        self._write(roots, source, settled=False)
        before = self._files(roots.project)
        code = build().dispatch(resume=mode.get("resume", False), review=mode.get("review", False))
        assert isinstance(code, ExitCode)
        assert self._files(roots.project) == before

    def test_a_topic_prints_its_lines(
        self,
        roots: ScopeRoots,
        probe: TtyProbe,
        source: SampleQuestionSource,
        build: Callable[..., Interview],
    ) -> None:
        self._write(roots, source)
        code = build().dispatch(topic="TT-01")
        assert isinstance(code, ExitCode)
        output = probe.output.getvalue()
        assert "TT-01" in output
        assert "Languages" in output

    def test_an_existing_record_is_followed_by_the_offer_to_resume(
        self,
        probe: TtyProbe,
        write_config: Callable[..., None],
        build: Callable[..., Interview],
    ) -> None:
        write_config()
        build().interview()
        probe.output.truncate(0)
        probe.output.seek(0)
        assert build().interview() == ExitCode.SUCCESS
        text = " ".join(probe.output.getvalue().split())
        kept = Interview.RECORD_KEPT.format(path=RECORD)
        offer = " ".join(Interview.RESUME_OFFER.split())
        assert kept in text
        assert offer in text
        assert text.index(kept) < text.index(offer)

    def test_a_new_record_is_not_followed_by_the_offer_to_resume(
        self,
        probe: TtyProbe,
        write_config: Callable[..., None],
        build: Callable[..., Interview],
    ) -> None:
        write_config()
        build().interview()
        assert " ".join(Interview.RESUME_OFFER.split()) not in " ".join(probe.output.getvalue().split())
