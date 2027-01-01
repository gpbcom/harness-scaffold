# 🎫 T9.33: The comment fixer, through the ticket flow and the person's code review

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The scheduled babysitting run now goes past watching: for the simple review comments of an open pull request it writes a fix plan into the ticket's own plan and waits for the person.
- Once the plan is approved, the fix is built by the ticket's own run, measured against the size bounds and judged by the QA fleet, then waits for the person's code review.
- After the person's push approval, one fix-up commit of the ticket's files is pushed, only if the branch has not moved, and each comment gets one marked answer.
- A fix that fails, is past the bounds or is declined is not pushed, and is reported.
- The person can approve the plans, then the pushes, of several pull requests in one answer or one by one. No agent answers for them.

## 🏗️ How it works

1. **Command:** `hscaffold board babysit` now runs `BoardBabysit` instead of the watch alone, in [`src/hscaffold/command/board/babysit/babysit.py:65`](../../../src/hscaffold/command/board/babysit/babysit.py#L65).
2. **Watch round:** `BoardBabysit.babysit` reads the configuration (plain Git stops here), builds the rounds, then runs the watch with `FixPlanGate` as its gate, in [`src/hscaffold/module/board/babysit/babysit.py:119-152`](../../../src/hscaffold/module/board/babysit/babysit.py#L119-L152).
3. **Opening a round:** the watch opens one only when a comment is pending, all pending ones are simple, no allowed comment is judged not simple and no round waits, in [`src/hscaffold/module/board/watch/watch.py:317`](../../../src/hscaffold/module/board/watch/watch.py#L317) and [`src/hscaffold/module/board/watch/watch.py:334`](../../../src/hscaffold/module/board/watch/watch.py#L334).
4. **Fix plan:** `FixPlanGate.open_round` reads the comments again from the host and the pull request's files from the local diff, then has the writer add the tasks, in [`src/hscaffold/module/board/babysit/plan/plan.py:97`](../../../src/hscaffold/module/board/babysit/plan/plan.py#L97). Any failure holds the round with the cause.
5. **Tasks:** for each comment `FixPlanWriter.write` adds a test-writer task and an implementer task that depends on it, quotes the body as untrusted data, rearranges the waves and rewrites [`PLAN.md`](PLAN.md), which awaits approval again, in [`src/hscaffold/module/board/babysit/plan/writer/writer.py:242`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L242) (the pair in [`src/hscaffold/module/board/babysit/plan/writer/writer.py:164`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L164), the quoting in [`src/hscaffold/module/board/babysit/plan/writer/writer.py:134`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L134)).
6. **After the watch:** rounds of pull requests whose watch file is gone have their worktrees removed, and rounds whose head moved since their fix was built are set back to `running`, in [`src/hscaffold/module/board/babysit/babysit.py:147-150`](../../../src/hscaffold/module/board/babysit/babysit.py#L147-L150) and [`src/hscaffold/module/board/babysit/round/round.py:565`](../../../src/hscaffold/module/board/babysit/round/round.py#L565).
7. **Advancing:** `FixRounds.advance` loads the rounds (clearing the stopped ones), then runs the plan gate, the work, the review gate and the push, in [`src/hscaffold/module/board/babysit/round/round.py:598`](../../../src/hscaffold/module/board/babysit/round/round.py#L598).
8. **Plan gate:** an approval already on the plan starts the round. Otherwise one batched question is asked, and a typed yes is recorded through the ticket flow's own approval classes, in [`src/hscaffold/module/board/babysit/round/round.py:361`](../../../src/hscaffold/module/board/babysit/round/round.py#L361), [`src/hscaffold/module/board/babysit/approval/approval.py:134`](../../../src/hscaffold/module/board/babysit/approval/approval.py#L134) and [`src/hscaffold/module/board/babysit/gate/gate.py:87`](../../../src/hscaffold/module/board/babysit/gate/gate.py#L87).
9. **Build:** `FixBuild` runs the ticket's own flow, in [`src/hscaffold/module/board/babysit/build/build.py:44`](../../../src/hscaffold/module/board/babysit/build/build.py#L44); a `SETicketError` stops the round with its cause.
10. **Bounds:** the files of the round, less those of its test-writer tasks, are measured against `HEAD` and compared with `max-files` and `max-lines`, in [`src/hscaffold/module/board/babysit/round/round.py:404`](../../../src/hscaffold/module/board/babysit/round/round.py#L404), [`src/hscaffold/module/board/babysit/round/round.py:318`](../../../src/hscaffold/module/board/babysit/round/round.py#L318) and [`src/hscaffold/module/board/babysit/bound/bound.py:140`](../../../src/hscaffold/module/board/babysit/bound/bound.py#L140).
11. **QA fleet:** `FleetRoundQa` runs a commit run on the folder that holds the uncommitted fix, in [`src/hscaffold/module/board/babysit/qa/fleet/fleet.py:111`](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py#L111). A verdict that does not pass stops the round. A pass sets the push line to await the code review and sends one notice, in [`src/hscaffold/module/board/babysit/round/round.py:428`](../../../src/hscaffold/module/board/babysit/round/round.py#L428).
12. **Review gate:** the push line of the ticket, or the batched question, sends the round to `pushing`, in [`src/hscaffold/module/board/babysit/round/round.py:383`](../../../src/hscaffold/module/board/babysit/round/round.py#L383).
13. **Push:** `RoundPush.push` refuses a pull request that cannot be read, is not open or has a new head, then commits and pushes through `TicketFixup`, in [`src/hscaffold/module/board/babysit/push/push.py:146`](../../../src/hscaffold/module/board/babysit/push/push.py#L146) and [`src/hscaffold/module/board/babysit/push/push.py:64`](../../../src/hscaffold/module/board/babysit/push/push.py#L64).
14. **Answers:** the outcome `pushed` is written first, then one marked reply per comment is posted; the round is cleared once none waits, in [`src/hscaffold/module/board/babysit/round/round.py:504`](../../../src/hscaffold/module/board/babysit/round/round.py#L504), [`src/hscaffold/module/board/babysit/round/round.py:490`](../../../src/hscaffold/module/board/babysit/round/round.py#L490) and [`src/hscaffold/module/board/babysit/answer/answer.py:149`](../../../src/hscaffold/module/board/babysit/answer/answer.py#L149).

```mermaid
sequenceDiagram
    actor P as Person
    participant B as BoardBabysit
    participant W as BoardWatch
    participant R as FixRounds
    participant T as Ticket flow
    participant H as Git host
    B->>W: watch round with FixPlanGate
    W->>T: write the fix tasks into PLAN.md
    B->>R: advance
    R->>P: approve the plan?
    R->>T: build, then measure the diff
    R->>R: QA fleet verdict
    R->>P: approve the push?
    R->>H: head check, fix-up commit, push
    R->>H: one answer per comment
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/board/babysit/babysit.py`](../../../src/hscaffold/command/board/babysit/babysit.py) | Modified | [13](../../../src/hscaffold/command/board/babysit/babysit.py#L13), [65](../../../src/hscaffold/command/board/babysit/babysit.py#L65) | +2 | −2 |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | Modified | [114-116](../../../src/hscaffold/model/module/board/README.md#L114), [800-829](../../../src/hscaffold/model/module/board/README.md#L800), [944-946](../../../src/hscaffold/model/module/board/README.md#L944), [958-960](../../../src/hscaffold/model/module/board/README.md#L958), [968](../../../src/hscaffold/model/module/board/README.md#L968) | +40 | −2 |
| [`src/hscaffold/model/module/board/watch/answer/__init__.py`](../../../src/hscaffold/model/module/board/watch/answer/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/watch/answer/answer.py`](../../../src/hscaffold/model/module/board/watch/answer/answer.py) | Added | [1-69](../../../src/hscaffold/model/module/board/watch/answer/answer.py#L1) | +69 | −0 |
| [`src/hscaffold/model/module/board/watch/answer/exception/__init__.py`](../../../src/hscaffold/model/module/board/watch/answer/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/board/watch/answer/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/board/watch/answer/exception/gate_answer_exceptions.py`](../../../src/hscaffold/model/module/board/watch/answer/exception/gate_answer_exceptions.py) | Added | [1-16](../../../src/hscaffold/model/module/board/watch/answer/exception/gate_answer_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/model/module/board/watch/diff/__init__.py`](../../../src/hscaffold/model/module/board/watch/diff/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/watch/diff/diff.py`](../../../src/hscaffold/model/module/board/watch/diff/diff.py) | Added | [1-85](../../../src/hscaffold/model/module/board/watch/diff/diff.py#L1) | +85 | −0 |
| [`src/hscaffold/model/module/board/watch/diff/exception/__init__.py`](../../../src/hscaffold/model/module/board/watch/diff/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/board/watch/diff/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/board/watch/diff/exception/fix_diff_exceptions.py`](../../../src/hscaffold/model/module/board/watch/diff/exception/fix_diff_exceptions.py) | Added | [1-16](../../../src/hscaffold/model/module/board/watch/diff/exception/fix_diff_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/model/module/board/watch/enums.py`](../../../src/hscaffold/model/module/board/watch/enums.py) | Modified | [47-61](../../../src/hscaffold/model/module/board/watch/enums.py#L47) | +15 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [229-230](../../../src/hscaffold/module/board/README.md#L229), [1186-1189](../../../src/hscaffold/module/board/README.md#L1186), [1272](../../../src/hscaffold/module/board/README.md#L1272), [1274-1348](../../../src/hscaffold/module/board/README.md#L1274), [1384-1397](../../../src/hscaffold/module/board/README.md#L1384) | +96 | −9 |
| [`src/hscaffold/module/board/babysit/__init__.py`](../../../src/hscaffold/module/board/babysit/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/answer/__init__.py`](../../../src/hscaffold/module/board/babysit/answer/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/answer/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/answer/answer.py`](../../../src/hscaffold/module/board/babysit/answer/answer.py) | Added | [1-168](../../../src/hscaffold/module/board/babysit/answer/answer.py#L1) | +168 | −0 |
| [`src/hscaffold/module/board/babysit/approval/__init__.py`](../../../src/hscaffold/module/board/babysit/approval/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/approval/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/approval/approval.py`](../../../src/hscaffold/module/board/babysit/approval/approval.py) | Added | [1-166](../../../src/hscaffold/module/board/babysit/approval/approval.py#L1) | +166 | −0 |
| [`src/hscaffold/module/board/babysit/babysit.py`](../../../src/hscaffold/module/board/babysit/babysit.py) | Added | [1-152](../../../src/hscaffold/module/board/babysit/babysit.py#L1) | +152 | −0 |
| [`src/hscaffold/module/board/babysit/bound/__init__.py`](../../../src/hscaffold/module/board/babysit/bound/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/bound/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/bound/bound.py`](../../../src/hscaffold/module/board/babysit/bound/bound.py) | Added | [1-158](../../../src/hscaffold/module/board/babysit/bound/bound.py#L1) | +158 | −0 |
| [`src/hscaffold/module/board/babysit/build/__init__.py`](../../../src/hscaffold/module/board/babysit/build/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/build/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/build/build.py`](../../../src/hscaffold/module/board/babysit/build/build.py) | Added | [1-59](../../../src/hscaffold/module/board/babysit/build/build.py#L1) | +59 | −0 |
| [`src/hscaffold/module/board/babysit/clean/__init__.py`](../../../src/hscaffold/module/board/babysit/clean/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/clean/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/clean/clean.py`](../../../src/hscaffold/module/board/babysit/clean/clean.py) | Added | [1-61](../../../src/hscaffold/module/board/babysit/clean/clean.py#L1) | +61 | −0 |
| [`src/hscaffold/module/board/babysit/exception/__init__.py`](../../../src/hscaffold/module/board/babysit/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/module/board/babysit/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/module/board/babysit/exception/babysit_errors.py`](../../../src/hscaffold/module/board/babysit/exception/babysit_errors.py) | Added | [1-58](../../../src/hscaffold/module/board/babysit/exception/babysit_errors.py#L1) | +58 | −0 |
| [`src/hscaffold/module/board/babysit/gate/__init__.py`](../../../src/hscaffold/module/board/babysit/gate/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/gate/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/gate/gate.py`](../../../src/hscaffold/module/board/babysit/gate/gate.py) | Added | [1-131](../../../src/hscaffold/module/board/babysit/gate/gate.py#L1) | +131 | −0 |
| [`src/hscaffold/module/board/babysit/notice/__init__.py`](../../../src/hscaffold/module/board/babysit/notice/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/notice/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/notice/notice.py`](../../../src/hscaffold/module/board/babysit/notice/notice.py) | Added | [1-111](../../../src/hscaffold/module/board/babysit/notice/notice.py#L1) | +111 | −0 |
| [`src/hscaffold/module/board/babysit/plan/__init__.py`](../../../src/hscaffold/module/board/babysit/plan/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/plan/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/plan/plan.py`](../../../src/hscaffold/module/board/babysit/plan/plan.py) | Added | [1-132](../../../src/hscaffold/module/board/babysit/plan/plan.py#L1) | +132 | −0 |
| [`src/hscaffold/module/board/babysit/plan/writer/__init__.py`](../../../src/hscaffold/module/board/babysit/plan/writer/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/plan/writer/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/plan/writer/writer.py`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py) | Added | [1-283](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L1) | +283 | −0 |
| [`src/hscaffold/module/board/babysit/push/__init__.py`](../../../src/hscaffold/module/board/babysit/push/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/push/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/push/push.py`](../../../src/hscaffold/module/board/babysit/push/push.py) | Added | [1-166](../../../src/hscaffold/module/board/babysit/push/push.py#L1) | +166 | −0 |
| [`src/hscaffold/module/board/babysit/qa/__init__.py`](../../../src/hscaffold/module/board/babysit/qa/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/qa/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/qa/fleet/__init__.py`](../../../src/hscaffold/module/board/babysit/qa/fleet/__init__.py) | Added | [1](../../../src/hscaffold/module/board/babysit/qa/fleet/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/babysit/qa/fleet/fleet.py`](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py) | Added | [1-167](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py#L1) | +167 | −0 |
| [`src/hscaffold/module/board/babysit/qa/qa.py`](../../../src/hscaffold/module/board/babysit/qa/qa.py) | Added | [1-44](../../../src/hscaffold/module/board/babysit/qa/qa.py#L1) | +44 | −0 |
| [`src/hscaffold/module/board/babysit/round/__init__.py`](../../../src/hscaffold/module/board/babysit/round/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/babysit/round/round.py`](../../../src/hscaffold/module/board/babysit/round/round.py) | Added | [1-617](../../../src/hscaffold/module/board/babysit/round/round.py#L1) | +617 | −0 |
| [`src/hscaffold/module/board/watch/watch.py`](../../../src/hscaffold/module/board/watch/watch.py) | Modified | [318](../../../src/hscaffold/module/board/watch/watch.py#L318), [326-328](../../../src/hscaffold/module/board/watch/watch.py#L326), [334-335](../../../src/hscaffold/module/board/watch/watch.py#L334) | +6 | −2 |
| [`tests/command/board/babysit/test_babysit.py`](../../../tests/command/board/babysit/test_babysit.py) | Modified | [98-105](../../../tests/command/board/babysit/test_babysit.py#L98) | +8 | −0 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [389-438](../../../tests/e2e/README.md#L389), [479-492](../../../tests/e2e/README.md#L479) | +64 | −0 |
| [`tests/e2e/board/babysit/conftest.py`](../../../tests/e2e/board/babysit/conftest.py) | Added | [1-102](../../../tests/e2e/board/babysit/conftest.py#L1) | +102 | −0 |
| [`tests/e2e/board/babysit/fake/agent.py`](../../../tests/e2e/board/babysit/fake/agent.py) | Added | [1-42](../../../tests/e2e/board/babysit/fake/agent.py#L1) | +42 | −0 |
| [`tests/e2e/board/babysit/fake/host.py`](../../../tests/e2e/board/babysit/fake/host.py) | Added | [1-43](../../../tests/e2e/board/babysit/fake/host.py#L1) | +43 | −0 |
| [`tests/e2e/board/babysit/fake/lookup.py`](../../../tests/e2e/board/babysit/fake/lookup.py) | Added | [1-18](../../../tests/e2e/board/babysit/fake/lookup.py#L1) | +18 | −0 |
| [`tests/e2e/board/babysit/fake/push.py`](../../../tests/e2e/board/babysit/fake/push.py) | Added | [1-45](../../../tests/e2e/board/babysit/fake/push.py#L1) | +45 | −0 |
| [`tests/e2e/board/babysit/fake/qa.py`](../../../tests/e2e/board/babysit/fake/qa.py) | Added | [1-43](../../../tests/e2e/board/babysit/fake/qa.py#L1) | +43 | −0 |
| [`tests/e2e/board/babysit/helpers.py`](../../../tests/e2e/board/babysit/helpers.py) | Added | [1-283](../../../tests/e2e/board/babysit/helpers.py#L1) | +283 | −0 |
| [`tests/e2e/board/babysit/test_gate.py`](../../../tests/e2e/board/babysit/test_gate.py) | Added | [1-157](../../../tests/e2e/board/babysit/test_gate.py#L1) | +157 | −0 |
| [`tests/e2e/board/babysit/test_push.py`](../../../tests/e2e/board/babysit/test_push.py) | Added | [1-139](../../../tests/e2e/board/babysit/test_push.py#L1) | +139 | −0 |
| [`tests/e2e/board/babysit/test_safety.py`](../../../tests/e2e/board/babysit/test_safety.py) | Added | [1-128](../../../tests/e2e/board/babysit/test_safety.py#L1) | +128 | −0 |
| [`tests/e2e/board/babysit/test_stop.py`](../../../tests/e2e/board/babysit/test_stop.py) | Added | [1-193](../../../tests/e2e/board/babysit/test_stop.py#L1) | +193 | −0 |
| [`tests/model/module/board/watch/answer/test_answer.py`](../../../tests/model/module/board/watch/answer/test_answer.py) | Added | [1-81](../../../tests/model/module/board/watch/answer/test_answer.py#L1) | +81 | −0 |
| [`tests/model/module/board/watch/diff/test_diff.py`](../../../tests/model/module/board/watch/diff/test_diff.py) | Added | [1-68](../../../tests/model/module/board/watch/diff/test_diff.py#L1) | +68 | −0 |
| [`tests/model/module/board/watch/test_enums.py`](../../../tests/model/module/board/watch/test_enums.py) | Modified | [11-17](../../../tests/model/module/board/watch/test_enums.py#L11), [40](../../../tests/model/module/board/watch/test_enums.py#L40), [67-69](../../../tests/model/module/board/watch/test_enums.py#L67) | +11 | −1 |
| [`tests/module/board/babysit/answer/stand_in_host.py`](../../../tests/module/board/babysit/answer/stand_in_host.py) | Added | [1-50](../../../tests/module/board/babysit/answer/stand_in_host.py#L1) | +50 | −0 |
| [`tests/module/board/babysit/answer/test_answer.py`](../../../tests/module/board/babysit/answer/test_answer.py) | Added | [1-185](../../../tests/module/board/babysit/answer/test_answer.py#L1) | +185 | −0 |
| [`tests/module/board/babysit/approval/test_approval.py`](../../../tests/module/board/babysit/approval/test_approval.py) | Added | [1-180](../../../tests/module/board/babysit/approval/test_approval.py#L1) | +180 | −0 |
| [`tests/module/board/babysit/babysit/test_babysit.py`](../../../tests/module/board/babysit/babysit/test_babysit.py) | Added | [1-79](../../../tests/module/board/babysit/babysit/test_babysit.py#L1) | +79 | −0 |
| [`tests/module/board/babysit/bound/test_bound.py`](../../../tests/module/board/babysit/bound/test_bound.py) | Added | [1-76](../../../tests/module/board/babysit/bound/test_bound.py#L1) | +76 | −0 |
| [`tests/module/board/babysit/build/test_build.py`](../../../tests/module/board/babysit/build/test_build.py) | Added | [1-33](../../../tests/module/board/babysit/build/test_build.py#L1) | +33 | −0 |
| [`tests/module/board/babysit/clean/test_clean.py`](../../../tests/module/board/babysit/clean/test_clean.py) | Added | [1-48](../../../tests/module/board/babysit/clean/test_clean.py#L1) | +48 | −0 |
| [`tests/module/board/babysit/exception/test_babysit_errors.py`](../../../tests/module/board/babysit/exception/test_babysit_errors.py) | Added | [1-53](../../../tests/module/board/babysit/exception/test_babysit_errors.py#L1) | +53 | −0 |
| [`tests/module/board/babysit/gate/test_gate.py`](../../../tests/module/board/babysit/gate/test_gate.py) | Added | [1-82](../../../tests/module/board/babysit/gate/test_gate.py#L1) | +82 | −0 |
| [`tests/module/board/babysit/notice/recording_sink.py`](../../../tests/module/board/babysit/notice/recording_sink.py) | Added | [1-22](../../../tests/module/board/babysit/notice/recording_sink.py#L1) | +22 | −0 |
| [`tests/module/board/babysit/notice/test_notice.py`](../../../tests/module/board/babysit/notice/test_notice.py) | Added | [1-135](../../../tests/module/board/babysit/notice/test_notice.py#L1) | +135 | −0 |
| [`tests/module/board/babysit/plan/stand_in_host.py`](../../../tests/module/board/babysit/plan/stand_in_host.py) | Added | [1-87](../../../tests/module/board/babysit/plan/stand_in_host.py#L1) | +87 | −0 |
| [`tests/module/board/babysit/plan/test_plan.py`](../../../tests/module/board/babysit/plan/test_plan.py) | Added | [1-170](../../../tests/module/board/babysit/plan/test_plan.py#L1) | +170 | −0 |
| [`tests/module/board/babysit/plan/writer/test_writer.py`](../../../tests/module/board/babysit/plan/writer/test_writer.py) | Added | [1-191](../../../tests/module/board/babysit/plan/writer/test_writer.py#L1) | +191 | −0 |
| [`tests/module/board/babysit/push/recording_push.py`](../../../tests/module/board/babysit/push/recording_push.py) | Added | [1-23](../../../tests/module/board/babysit/push/recording_push.py#L1) | +23 | −0 |
| [`tests/module/board/babysit/push/stand_in_host.py`](../../../tests/module/board/babysit/push/stand_in_host.py) | Added | [1-23](../../../tests/module/board/babysit/push/stand_in_host.py#L1) | +23 | −0 |
| [`tests/module/board/babysit/push/test_push.py`](../../../tests/module/board/babysit/push/test_push.py) | Added | [1-107](../../../tests/module/board/babysit/push/test_push.py#L1) | +107 | −0 |
| [`tests/module/board/babysit/qa/fleet/test_fleet.py`](../../../tests/module/board/babysit/qa/fleet/test_fleet.py) | Added | [1-80](../../../tests/module/board/babysit/qa/fleet/test_fleet.py#L1) | +80 | −0 |
| [`tests/module/board/babysit/round/round/conftest.py`](../../../tests/module/board/babysit/round/round/conftest.py) | Added | [1-88](../../../tests/module/board/babysit/round/round/conftest.py#L1) | +88 | −0 |
| [`tests/module/board/babysit/round/round/fake/approval.py`](../../../tests/module/board/babysit/round/round/fake/approval.py) | Added | [1-25](../../../tests/module/board/babysit/round/round/fake/approval.py#L1) | +25 | −0 |
| [`tests/module/board/babysit/round/round/fake/build.py`](../../../tests/module/board/babysit/round/round/fake/build.py) | Added | [1-31](../../../tests/module/board/babysit/round/round/fake/build.py#L1) | +31 | −0 |
| [`tests/module/board/babysit/round/round/fake/clean/recorder.py`](../../../tests/module/board/babysit/round/round/fake/clean/recorder.py) | Added | [1-20](../../../tests/module/board/babysit/round/round/fake/clean/recorder.py#L1) | +20 | −0 |
| [`tests/module/board/babysit/round/round/fake/gates.py`](../../../tests/module/board/babysit/round/round/fake/gates.py) | Added | [1-35](../../../tests/module/board/babysit/round/round/fake/gates.py#L1) | +35 | −0 |
| [`tests/module/board/babysit/round/round/fake/push.py`](../../../tests/module/board/babysit/round/round/fake/push.py) | Added | [1-28](../../../tests/module/board/babysit/round/round/fake/push.py#L1) | +28 | −0 |
| [`tests/module/board/babysit/round/round/fake/qa.py`](../../../tests/module/board/babysit/round/round/fake/qa.py) | Added | [1-31](../../../tests/module/board/babysit/round/round/fake/qa.py#L1) | +31 | −0 |
| [`tests/module/board/babysit/round/round/helpers.py`](../../../tests/module/board/babysit/round/round/helpers.py) | Added | [1-143](../../../tests/module/board/babysit/round/round/helpers.py#L1) | +143 | −0 |
| [`tests/module/board/babysit/round/round/test_build.py`](../../../tests/module/board/babysit/round/round/test_build.py) | Added | [1-109](../../../tests/module/board/babysit/round/round/test_build.py#L1) | +109 | −0 |
| [`tests/module/board/babysit/round/round/test_plan.py`](../../../tests/module/board/babysit/round/round/test_plan.py) | Added | [1-83](../../../tests/module/board/babysit/round/round/test_plan.py#L1) | +83 | −0 |
| [`tests/module/board/babysit/round/round/test_push.py`](../../../tests/module/board/babysit/round/round/test_push.py) | Added | [1-196](../../../tests/module/board/babysit/round/round/test_push.py#L1) | +196 | −0 |
| [`tests/module/board/babysit/round/round/test_stop.py`](../../../tests/module/board/babysit/round/round/test_stop.py) | Added | [1-63](../../../tests/module/board/babysit/round/round/test_stop.py#L1) | +63 | −0 |
| **89 files** | | | **+6775** | **−16** |
<!-- /changes -->

- [`src/hscaffold/command/board/babysit/babysit.py`](../../../src/hscaffold/command/board/babysit/babysit.py), lines [`src/hscaffold/command/board/babysit/babysit.py:13`](../../../src/hscaffold/command/board/babysit/babysit.py#L13) and [`src/hscaffold/command/board/babysit/babysit.py:65`](../../../src/hscaffold/command/board/babysit/babysit.py#L65): the command calls `BoardBabysit` and still holds no logic.
- [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md), lines [`src/hscaffold/model/module/board/README.md:767-807`](../../../src/hscaffold/model/module/board/README.md#L767-L807): the gate answers and the fix diff, with their rows and tree entries.
- [`src/hscaffold/model/module/board/watch/answer/answer.py`](../../../src/hscaffold/model/module/board/watch/answer/answer.py) (class at [`src/hscaffold/model/module/board/watch/answer/answer.py:17`](../../../src/hscaffold/model/module/board/watch/answer/answer.py#L17)), [`src/hscaffold/model/module/board/watch/diff/diff.py`](../../../src/hscaffold/model/module/board/watch/diff/diff.py) (class at [`src/hscaffold/model/module/board/watch/diff/diff.py:13`](../../../src/hscaffold/model/module/board/watch/diff/diff.py#L13)) and their exception packages: the two new models. [`src/hscaffold/model/module/board/watch/enums.py`](../../../src/hscaffold/model/module/board/watch/enums.py), lines [`src/hscaffold/model/module/board/watch/enums.py:47-61`](../../../src/hscaffold/model/module/board/watch/enums.py#L47-L61), adds `GateDecision`.
- [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md), lines [`src/hscaffold/module/board/README.md:1235-1309`](../../../src/hscaffold/module/board/README.md#L1235-L1309): how a fix round works and the classes of the babysit package.
- [`src/hscaffold/module/board/babysit/babysit.py`](../../../src/hscaffold/module/board/babysit/babysit.py) (lines [`src/hscaffold/module/board/babysit/babysit.py:35-152`](../../../src/hscaffold/module/board/babysit/babysit.py#L35-L152)): the run that joins the watch round to the fix rounds.
- [`src/hscaffold/module/board/babysit/round/round.py`](../../../src/hscaffold/module/board/babysit/round/round.py) (lines [`src/hscaffold/module/board/babysit/round/round.py:36-617`](../../../src/hscaffold/module/board/babysit/round/round.py#L36-L617)): `FixRounds`, the state machine of the gates.
- [`src/hscaffold/module/board/babysit/plan/writer/writer.py`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py) and [`src/hscaffold/module/board/babysit/plan/plan.py`](../../../src/hscaffold/module/board/babysit/plan/plan.py): the fix plan writer and the gate that opens a round.
- [`src/hscaffold/module/board/babysit/gate/gate.py`](../../../src/hscaffold/module/board/babysit/gate/gate.py), [`src/hscaffold/module/board/babysit/build/build.py`](../../../src/hscaffold/module/board/babysit/build/build.py) and [`src/hscaffold/module/board/babysit/clean/clean.py`](../../../src/hscaffold/module/board/babysit/clean/clean.py): thin wrappers of the ticket flow (approvals and push line, the run, the worktrees).
- [`src/hscaffold/module/board/babysit/bound/bound.py`](../../../src/hscaffold/module/board/babysit/bound/bound.py), [`src/hscaffold/module/board/babysit/qa/qa.py`](../../../src/hscaffold/module/board/babysit/qa/qa.py) and [`src/hscaffold/module/board/babysit/qa/fleet/fleet.py`](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py): the diff measure, the QA port and its fleet implementation.
- [`src/hscaffold/module/board/babysit/push/push.py`](../../../src/hscaffold/module/board/babysit/push/push.py) and [`src/hscaffold/module/board/babysit/answer/answer.py`](../../../src/hscaffold/module/board/babysit/answer/answer.py): the guarded push and the answers.
- [`src/hscaffold/module/board/babysit/approval/approval.py`](../../../src/hscaffold/module/board/babysit/approval/approval.py) and [`src/hscaffold/module/board/babysit/notice/notice.py`](../../../src/hscaffold/module/board/babysit/notice/notice.py): the batched question and the two notices.
- [`src/hscaffold/module/board/babysit/exception/babysit_errors.py`](../../../src/hscaffold/module/board/babysit/exception/babysit_errors.py): the `SEBabysitError` family.
- [`src/hscaffold/module/board/watch/watch.py`](../../../src/hscaffold/module/board/watch/watch.py), lines [`src/hscaffold/module/board/watch/watch.py:334-335`](../../../src/hscaffold/module/board/watch/watch.py#L334-L335): an allowed comment judged not simple now holds every round of its pull request.
- [`tests/e2e/board/babysit/helpers.py`](../../../tests/e2e/board/babysit/helpers.py), [`tests/e2e/board/babysit/conftest.py`](../../../tests/e2e/board/babysit/conftest.py) and the stand-ins such as [`tests/e2e/board/babysit/fake/agent.py`](../../../tests/e2e/board/babysit/fake/agent.py) and [`tests/e2e/board/babysit/fake/push.py`](../../../tests/e2e/board/babysit/fake/push.py): the end-to-end fix round; the tests are [`tests/e2e/board/babysit/test_gate.py`](../../../tests/e2e/board/babysit/test_gate.py), [`tests/e2e/board/babysit/test_push.py`](../../../tests/e2e/board/babysit/test_push.py), [`tests/e2e/board/babysit/test_safety.py`](../../../tests/e2e/board/babysit/test_safety.py) and [`tests/e2e/board/babysit/test_stop.py`](../../../tests/e2e/board/babysit/test_stop.py). [`tests/e2e/README.md`](../../../tests/e2e/README.md), lines [`tests/e2e/README.md:389-438`](../../../tests/e2e/README.md#L389-L438), documents them.
- The other files of the table under `tests/` are the unit tests of the models, of each class of the package and of the command, with their stand-ins.

## 🧪 How to test it

```bash
uv run pytest tests/module/board/babysit -n 2
uv run pytest tests/e2e/board/babysit -n 2
uv run pytest tests/model/module/board/watch -n 2
uv run pytest tests/command/board/babysit -n 2
```

The first runs the classes of the package against stand-ins, the second whole fix rounds, the third the models and enums, and the last the command.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed.
- [Onto develop](tests-evidences/onto-develop.txt): passed.
- [Ruff format](tests-evidences/ruff-format.txt): passed.
- [Ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [Mypy](tests-evidences/mypy.txt): no issues in 9104 source files.
- [Pytest](tests-evidences/pytest.txt): 58717 passed, 85 skipped, 38 xfailed.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan check](tests-evidences/plan-view.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no finding.

## 🧐 Assumptions accepted

- BR-F6-08 'tests not counted' is applied by leaving out the files of the round's test-writer tasks, which `FixPlanWriter._tests` chose with the writer's own test-path rule (test_ name, `PlanArrangement.TEST_FOLDERS`). This is the rule the round-1 finding asked for, and the tests are still pushed through `_paths`.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/board/babysit/plan/writer/writer.py`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py) | [`src/hscaffold/module/board/babysit/plan/writer/writer.py:238`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py#L238), `files()` picks the tasks whose title starts with `round_id`. Match on `f"{round_id}:"`, so that a round id can never match a longer one. Ids are fixed-length timestamps today, so this does not break anything yet. |
| [`src/hscaffold/module/board/babysit/answer/answer.py`](../../../src/hscaffold/module/board/babysit/answer/answer.py), [`tests/module/board/babysit/answer/test_answer.py`](../../../tests/module/board/babysit/answer/test_answer.py) | `RoundAnswers._answered` counts any marked comment later in the same thread. Take two pushed comments in one thread where the answer to the first is posted and the second fails: on the next run the second counts as answered and never gets its reply. Look for the exact `body(fix_sha)` reply, or record the reply id, so that each comment gets its own answer. |
| `docs/specs/07-questions/`, [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | `FleetRoundQa` passes an empty container command, so a real fleet run aborts and no fix is ever pushed in real use. Record the question of the fleet's container command for the owner, and say in the README's QA fleet bullet that the fleet cannot pass until it is decided. |
| [`src/hscaffold/module/board/babysit/qa/fleet/fleet.py`](../../../src/hscaffold/module/board/babysit/qa/fleet/fleet.py) | In a checkout without its tags, every release counts as not delivered and the regression scripts are skipped, so the QA gate gets weaker without a word. Log a WARNING, or give not-set-up, when the releases page lists releases but no `v*` tag is found. |
| `docs/specs/07-questions/` | A not-simple comment holds every later round on its pull request until it is edited, and deleting it on the host does not release it. UC-F6-08 step 8 speaks of the 'new' comments. This is accepted as the conservative reading, but record it as an open question for the owner. |
| [`src/hscaffold/module/board/babysit/round/round.py`](../../../src/hscaffold/module/board/babysit/round/round.py) | An `SETicketPlanStale` or `SEApprovalError` from `approve_plan`, or an `SEApprovalError` or `SETicketPushRefused` from `push_approved`, ends the whole advance, and the other pull requests' rounds wait for the next run. Consider stopping or holding only the round that failed. |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md), [`tests/e2e/README.md`](../../../tests/e2e/README.md) | The model README says a round stops at 'three gates' (plan, code review, push), but code review and push are one gate. The e2e README says 'one new process per run', but each run is a new `BoardBabysit` in the same process. |
| [`src/hscaffold/module/board/babysit/answer/answer.py`](../../../src/hscaffold/module/board/babysit/answer/answer.py) | Change the `catalog(BoardWatchCatalog):` docstring entries to the usual `catalog (BoardWatchCatalog):` form if the British-English scanner can skip them some other way. |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | The rewritten 'The plan gate' bullet says each of the two tasks 'carries the comment's file and line and the files of the pull request and their tests'. In `FixPlanWriter._pair` the test-writer task owns only the comment file's tests, the implementer task owns only the comment's file, and neither brief lists the pull request's files. Suggested wording: 'Each brief names the comment's file and line; the test-writer task owns the tests of that file, taken from the pull request or mirrored under tests/.' Also wrap that line, which is now far past 120 characters. |
| [`src/hscaffold/module/board/babysit/round/round.py`](../../../src/hscaffold/module/board/babysit/round/round.py), [`src/hscaffold/module/board/babysit/plan/writer/writer.py`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py) | `FixRounds._code_files` picks out the test-writer tasks by the literal `"test-writer"`, which repeats the literal in `FixPlanWriter._pair`. Share one constant or the agent enum, so the two cannot drift apart. `_code_files` also reads the plan twice, once itself and once through `writer.files`. A single `FixPlanWriter` method that returns the round's code files would read it once. |
| [`src/hscaffold/module/board/babysit/round/round.py`](../../../src/hscaffold/module/board/babysit/round/round.py), [`src/hscaffold/module/board/babysit/plan/writer/writer.py`](../../../src/hscaffold/module/board/babysit/plan/writer/writer.py) | Round tasks are selected with `task.title.startswith(round_id)`, so round r1 would also pick up the tasks of a round r10. Match on the full prefix `f"{round_id}:"` instead. Separately, a comment on a test file now counts zero files against the bounds. That is consistent with 'tests not counted', but it is worth a test that records it. |
