# Review of T9.46, round 2 (confirm fixes)

**Verdict:** approve. No finding is blocking.

## What changed since round 1

- The README section "The record of what shaped a step" no longer says that every step of a run records what shaped its agent. It now says that a step *can* keep that record: the recorder stores it when its caller passes one, `StepShapingBuilder` builds it, and the run path does not yet build or pass one. So a real run's tasks hold no such record until a later ticket wires it in.
- The test evidence was run again on the ticket's own files and now passes: 53356 passed, 0 failed (it was 12 failed). The checks now include five more test files, whose expected prompts end with the run's time-limit line that `AgentRunRequestBuilder.TIME_LIMIT_LINE` adds.

## Acceptance criteria

Round 1 covered every criterion in full. This round only checked the fix. The evidence is `docs/tickets/T9.46/tests-evidences/verdict.json`, which reads `"passed": true`, with `pytest.txt`, `ruff-check.txt` and `ruff-format.txt` all passing.

## What to look at first

- `src/hscaffold/engine/orchestrator/README.md`, lines 439 to 447. I re-read every changed line against the code:
  - `RunJournalRecorder.task_ended(..., shaping: Optional[StepShaping] = None)` is in `src/hscaffold/engine/orchestrator/run/journal/journal.py`, line 729.
  - The signature of `StepShapingBuilder.build(pins, overrides, variants, output, company_source, company_version)` matches `src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py`, line 119.
  - The calls to `task_ended` in `src/hscaffold/module/ticket/run/wave/wave.py`, lines 378 to 385, pass no shaping. The README's statement that nothing is wired in yet is therefore true.
- Identity, permissions and company data isolation: this fix changes no code, and the record still holds names, versions, hashes and paths, never file contents.

## Assumptions accepted

- Building the record is not wired into the run path in this ticket (REQ-T06-27). The approved plan records this assumption, and the README now says it plainly.

## Follow-ups

None new.
