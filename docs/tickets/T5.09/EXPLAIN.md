# 🎫 T5.09: Review and the person's push approval

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- After the last wave, a ticket run asks a reviewer agent for a verdict on the whole diff of the ticket's own files.
- Only blocking findings are fixed, in at most two fix rounds, each followed by a confirm-only review. Follow-ups are listed and never hold the ticket.
- A run that stops on blocking findings saves them, and the next run confirms only those, never a new full review.
- A complete ticket ends uncommitted with `**Push:** 🟡 Awaiting code review` in its plan. A person writes the approval, and an approval written by an agent is refused and logged.

## 🏗️ How it works

1. **Gate on the push line:** `initialize` asks the gate whether a person approved a complete ticket, in [`src/hscaffold/module/ticket/run/run.py:180`](../../../src/hscaffold/module/ticket/run/run.py#L180). The gate reads the push line of the plan in [`src/hscaffold/module/ticket/push/approval/gate.py:140`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L140). A complete ticket whose line is not approved raises `SETicketPushAwaiting`, so the command exits non-zero and names the line ([`gate.py:149-154`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L149-L154)). An approval written inside an agent process raises `SETicketPushRefused` after the refusal is logged and recorded ([`gate.py:155-161`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L155-L161)). An approval written before every task is integrated is voided ([`gate.py:162-166`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L162-L166)).
2. **Waves run first:** `run` returns at once when the approval already passed ([`run.py:198-202`](../../../src/hscaffold/module/ticket/run/run.py#L198-L202)), otherwise it runs the waves as before.
3. **Review is built:** after the waves, the run builds the fix round, the reviewer call and `TicketReview`, then awaits `review()` ([`run.py:231-235`](../../../src/hscaffold/module/ticket/run/run.py#L231-L235)).
4. **The saved record seeds the mode:** `review()` reads `review-findings.json`. Open blocking findings mean a confirm review, none mean the one full review ([`src/hscaffold/module/ticket/review/review.py:141-149`](../../../src/hscaffold/module/ticket/review/review.py#L141-L149)). The record is read by [`src/hscaffold/module/ticket/review/record/record.py:53`](../../../src/hscaffold/module/ticket/review/record/record.py#L53) and its follow-ups seed the list ([`review.py:143`](../../../src/hscaffold/module/ticket/review/review.py#L143)).
5. **One ask:** `_ask` reads the diff of the own files, then calls the reviewer ([`review.py:100-117`](../../../src/hscaffold/module/ticket/review/review.py#L100-L117)). The diff is `git diff HEAD` of the own files plus each untracked file in full ([`src/hscaffold/module/ticket/review/diff/diff.py:80-98`](../../../src/hscaffold/module/ticket/review/diff/diff.py#L80-L98)). The reviewer prompt is filled and the answer validated, with one more attempt when it is refused ([`src/hscaffold/module/ticket/review/agent/agent.py:108-140`](../../../src/hscaffold/module/ticket/review/agent/agent.py#L108-L140)).
6. **Fix rounds:** while blocking findings remain and fewer than `FIX_ROUNDS_MAX` rounds ran, the fixer is called and a confirm review follows ([`review.py:154-160`](../../../src/hscaffold/module/ticket/review/review.py#L154-L160)). The fixer sends each finding only to the task that owns its file ([`src/hscaffold/module/ticket/review/fix/fix.py:80-100`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L80-L100)), integrates the fixes, then runs the done check ([`fix.py:102`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L102)).
7. **Stop or approve:** the record is written either way ([`review.py:161-169`](../../../src/hscaffold/module/ticket/review/review.py#L161-L169)). With blocking findings left, the review raises `SETicketReviewBlocked` ([`review.py:170-176`](../../../src/hscaffold/module/ticket/review/review.py#L170-L176)). Otherwise it writes [`REVIEW.md`](REVIEW.md) ([`src/hscaffold/module/ticket/review/note/note.py:93`](../../../src/hscaffold/module/ticket/review/note/note.py#L93)) and adds the follow-ups to [`PROGRESS.md`](PROGRESS.md) without duplicates ([`review.py:177-180`](../../../src/hscaffold/module/ticket/review/review.py#L177-L180), [`src/hscaffold/module/ticket/progress/progress.py:249-261`](../../../src/hscaffold/module/ticket/progress/progress.py#L249-L261)).
8. **Awaiting line:** `await_review` writes the awaiting push line, records the event and prints the next step ([`gate.py:172-192`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L172-L192)). The line is written by `write_push` ([`src/hscaffold/module/ticket/plan/document/document.py:557`](../../../src/hscaffold/module/ticket/plan/document/document.py#L557)). Nothing is committed.

```mermaid
flowchart TD
    A[ticket run] --> B{push approved by a person?}
    B -- yes --> Z[done, nothing runs]
    B -- awaiting --> X[refused, non-zero]
    B -- no line --> C[waves]
    C --> D{open blocking findings saved?}
    D -- yes --> E[confirm review]
    D -- no --> F[one full review]
    E --> G{blocking left?}
    F --> G
    G -- yes, rounds left --> H[fix round] --> E
    G -- yes, no rounds --> S[save record, stop]
    G -- no --> N[REVIEW.md, follow-ups, awaiting line]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [206](../../../src/hscaffold/conf/README.md#L206), [220-237](../../../src/hscaffold/conf/README.md#L220), [338](../../../src/hscaffold/conf/README.md#L338) | +20 | −2 |
| [`src/hscaffold/conf/templates/ticket/review/confirm.md`](../../../src/hscaffold/conf/templates/ticket/review/confirm.md) | Added | [1-39](../../../src/hscaffold/conf/templates/ticket/review/confirm.md#L1) | +39 | −0 |
| [`src/hscaffold/conf/templates/ticket/review/full.md`](../../../src/hscaffold/conf/templates/ticket/review/full.md) | Added | [1-38](../../../src/hscaffold/conf/templates/ticket/review/full.md#L1) | +38 | −0 |
| [`src/hscaffold/conf/templates/ticket/review/note.md`](../../../src/hscaffold/conf/templates/ticket/review/note.md) | Added | [1-8](../../../src/hscaffold/conf/templates/ticket/review/note.md#L1) | +8 | −0 |
| [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) | Modified | [47-50](../../../src/hscaffold/model/module/ticket/README.md#L47), [56-59](../../../src/hscaffold/model/module/ticket/README.md#L56), [322-342](../../../src/hscaffold/model/module/ticket/README.md#L322) | +29 | −1 |
| [`src/hscaffold/model/module/ticket/review/__init__.py`](../../../src/hscaffold/model/module/ticket/review/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/review/answer/__init__.py`](../../../src/hscaffold/model/module/ticket/review/answer/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/review/answer/answer.py`](../../../src/hscaffold/model/module/ticket/review/answer/answer.py) | Added | [1-148](../../../src/hscaffold/model/module/ticket/review/answer/answer.py#L1) | +148 | −0 |
| [`src/hscaffold/model/module/ticket/review/answer/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/review/answer/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/ticket/review/answer/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/ticket/review/answer/exception/review_answer_exceptions.py`](../../../src/hscaffold/model/module/ticket/review/answer/exception/review_answer_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/ticket/review/answer/exception/review_answer_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/ticket/review/enums.py`](../../../src/hscaffold/model/module/ticket/review/enums.py) | Added | [1-43](../../../src/hscaffold/model/module/ticket/review/enums.py#L1) | +43 | −0 |
| [`src/hscaffold/model/module/ticket/review/finding/__init__.py`](../../../src/hscaffold/model/module/ticket/review/finding/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/review/finding/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/review/finding/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/ticket/review/finding/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/ticket/review/finding/exception/review_finding_exceptions.py`](../../../src/hscaffold/model/module/ticket/review/finding/exception/review_finding_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/ticket/review/finding/exception/review_finding_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/ticket/review/finding/finding.py`](../../../src/hscaffold/model/module/ticket/review/finding/finding.py) | Added | [1-182](../../../src/hscaffold/model/module/ticket/review/finding/finding.py#L1) | +182 | −0 |
| [`src/hscaffold/model/module/ticket/review/record/__init__.py`](../../../src/hscaffold/model/module/ticket/review/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/review/record/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/review/record/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/ticket/review/record/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/ticket/review/record/exception/review_record_exceptions.py`](../../../src/hscaffold/model/module/ticket/review/record/exception/review_record_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/module/ticket/review/record/exception/review_record_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/ticket/review/record/record.py`](../../../src/hscaffold/model/module/ticket/review/record/record.py) | Added | [1-256](../../../src/hscaffold/model/module/ticket/review/record/record.py#L1) | +256 | −0 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [49-51](../../../src/hscaffold/module/ticket/README.md#L49), [69-70](../../../src/hscaffold/module/ticket/README.md#L69), [509-581](../../../src/hscaffold/module/ticket/README.md#L509), [694-705](../../../src/hscaffold/module/ticket/README.md#L694) | +90 | −0 |
| [`src/hscaffold/module/ticket/plan/document/document.py`](../../../src/hscaffold/module/ticket/plan/document/document.py) | Modified | [42](../../../src/hscaffold/module/ticket/plan/document/document.py#L42), [84](../../../src/hscaffold/module/ticket/plan/document/document.py#L84), [371-386](../../../src/hscaffold/module/ticket/plan/document/document.py#L371), [557-578](../../../src/hscaffold/module/ticket/plan/document/document.py#L557) | +40 | −0 |
| [`src/hscaffold/module/ticket/progress/progress.py`](../../../src/hscaffold/module/ticket/progress/progress.py) | Modified | [16](../../../src/hscaffold/module/ticket/progress/progress.py#L16), [23](../../../src/hscaffold/module/ticket/progress/progress.py#L23), [27](../../../src/hscaffold/module/ticket/progress/progress.py#L27), [39](../../../src/hscaffold/module/ticket/progress/progress.py#L39), [47](../../../src/hscaffold/module/ticket/progress/progress.py#L47), [51](../../../src/hscaffold/module/ticket/progress/progress.py#L51), [131-136](../../../src/hscaffold/module/ticket/progress/progress.py#L131), [237-261](../../../src/hscaffold/module/ticket/progress/progress.py#L237) | +37 | −3 |
| [`src/hscaffold/module/ticket/push/__init__.py`](../../../src/hscaffold/module/ticket/push/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/push/approval/__init__.py`](../../../src/hscaffold/module/ticket/push/approval/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/push/approval/exception/__init__.py`](../../../src/hscaffold/module/ticket/push/approval/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/module/ticket/push/approval/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py`](../../../src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py) | Added | [1-38](../../../src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/module/ticket/push/approval/gate.py`](../../../src/hscaffold/module/ticket/push/approval/gate.py) | Added | [1-192](../../../src/hscaffold/module/ticket/push/approval/gate.py#L1) | +192 | −0 |
| [`src/hscaffold/module/ticket/review/__init__.py`](../../../src/hscaffold/module/ticket/review/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/review/agent/__init__.py`](../../../src/hscaffold/module/ticket/review/agent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/review/agent/agent.py`](../../../src/hscaffold/module/ticket/review/agent/agent.py) | Added | [1-162](../../../src/hscaffold/module/ticket/review/agent/agent.py#L1) | +162 | −0 |
| [`src/hscaffold/module/ticket/review/diff/__init__.py`](../../../src/hscaffold/module/ticket/review/diff/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/review/diff/diff.py`](../../../src/hscaffold/module/ticket/review/diff/diff.py) | Added | [1-98](../../../src/hscaffold/module/ticket/review/diff/diff.py#L1) | +98 | −0 |
| [`src/hscaffold/module/ticket/review/exception/__init__.py`](../../../src/hscaffold/module/ticket/review/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/module/ticket/review/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/module/ticket/review/exception/ticket_review_errors.py`](../../../src/hscaffold/module/ticket/review/exception/ticket_review_errors.py) | Added | [1-48](../../../src/hscaffold/module/ticket/review/exception/ticket_review_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/ticket/review/fix/__init__.py`](../../../src/hscaffold/module/ticket/review/fix/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/review/fix/fix.py`](../../../src/hscaffold/module/ticket/review/fix/fix.py) | Added | [1-146](../../../src/hscaffold/module/ticket/review/fix/fix.py#L1) | +146 | −0 |
| [`src/hscaffold/module/ticket/review/note/__init__.py`](../../../src/hscaffold/module/ticket/review/note/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/review/note/note.py`](../../../src/hscaffold/module/ticket/review/note/note.py) | Added | [1-100](../../../src/hscaffold/module/ticket/review/note/note.py#L1) | +100 | −0 |
| [`src/hscaffold/module/ticket/review/record/__init__.py`](../../../src/hscaffold/module/ticket/review/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/review/record/record.py`](../../../src/hscaffold/module/ticket/review/record/record.py) | Added | [1-76](../../../src/hscaffold/module/ticket/review/record/record.py#L1) | +76 | −0 |
| [`src/hscaffold/module/ticket/review/review.py`](../../../src/hscaffold/module/ticket/review/review.py) | Added | [1-181](../../../src/hscaffold/module/ticket/review/review.py#L1) | +181 | −0 |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) | Modified | [23](../../../src/hscaffold/module/ticket/run/run.py#L23), [27-30](../../../src/hscaffold/module/ticket/run/run.py#L27), [38](../../../src/hscaffold/module/ticket/run/run.py#L38), [53](../../../src/hscaffold/module/ticket/run/run.py#L53), [63-64](../../../src/hscaffold/module/ticket/run/run.py#L63), [102](../../../src/hscaffold/module/ticket/run/run.py#L102), [153-154](../../../src/hscaffold/module/ticket/run/run.py#L153), [180-182](../../../src/hscaffold/module/ticket/run/run.py#L180), [188-194](../../../src/hscaffold/module/ticket/run/run.py#L188), [198-202](../../../src/hscaffold/module/ticket/run/run.py#L198), [231-236](../../../src/hscaffold/module/ticket/run/run.py#L231), [239](../../../src/hscaffold/module/ticket/run/run.py#L239) | +34 | −4 |
| [`tests/command/ticket/helpers.py`](../../../tests/command/ticket/helpers.py) | Modified | [31-32](../../../tests/command/ticket/helpers.py#L31) | +2 | −1 |
| [`tests/command/ticket/test_run.py`](../../../tests/command/ticket/test_run.py) | Modified | [33-34](../../../tests/command/ticket/test_run.py#L33), [94](../../../tests/command/ticket/test_run.py#L94), [105](../../../tests/command/ticket/test_run.py#L105) | +4 | −3 |
| [`tests/model/module/ticket/review/answer/test_answer.py`](../../../tests/model/module/ticket/review/answer/test_answer.py) | Added | [1-114](../../../tests/model/module/ticket/review/answer/test_answer.py#L1) | +114 | −0 |
| [`tests/model/module/ticket/review/finding/test_finding.py`](../../../tests/model/module/ticket/review/finding/test_finding.py) | Added | [1-148](../../../tests/model/module/ticket/review/finding/test_finding.py#L1) | +148 | −0 |
| [`tests/model/module/ticket/review/record/test_record.py`](../../../tests/model/module/ticket/review/record/test_record.py) | Added | [1-171](../../../tests/model/module/ticket/review/record/test_record.py#L1) | +171 | −0 |
| [`tests/model/module/ticket/review/test_enums.py`](../../../tests/model/module/ticket/review/test_enums.py) | Added | [1-44](../../../tests/model/module/ticket/review/test_enums.py#L1) | +44 | −0 |
| [`tests/module/ticket/plan/document/test_approve.py`](../../../tests/module/ticket/plan/document/test_approve.py) | Modified | [60-93](../../../tests/module/ticket/plan/document/test_approve.py#L60) | +34 | −0 |
| [`tests/module/ticket/progress/test_follow_up.py`](../../../tests/module/ticket/progress/test_follow_up.py) | Added | [1-76](../../../tests/module/ticket/progress/test_follow_up.py#L1) | +76 | −0 |
| [`tests/module/ticket/push/approval/exception/test_ticket_push_errors.py`](../../../tests/module/ticket/push/approval/exception/test_ticket_push_errors.py) | Added | [1-34](../../../tests/module/ticket/push/approval/exception/test_ticket_push_errors.py#L1) | +34 | −0 |
| [`tests/module/ticket/push/approval/gate/helpers.py`](../../../tests/module/ticket/push/approval/gate/helpers.py) | Added | [1-51](../../../tests/module/ticket/push/approval/gate/helpers.py#L1) | +51 | −0 |
| [`tests/module/ticket/push/approval/gate/test_await.py`](../../../tests/module/ticket/push/approval/gate/test_await.py) | Added | [1-69](../../../tests/module/ticket/push/approval/gate/test_await.py#L1) | +69 | −0 |
| [`tests/module/ticket/push/approval/gate/test_check.py`](../../../tests/module/ticket/push/approval/gate/test_check.py) | Added | [1-85](../../../tests/module/ticket/push/approval/gate/test_check.py#L1) | +85 | −0 |
| [`tests/module/ticket/review/agent/stand_in_reviewer.py`](../../../tests/module/ticket/review/agent/stand_in_reviewer.py) | Added | [1-59](../../../tests/module/ticket/review/agent/stand_in_reviewer.py#L1) | +59 | −0 |
| [`tests/module/ticket/review/agent/test_agent.py`](../../../tests/module/ticket/review/agent/test_agent.py) | Added | [1-167](../../../tests/module/ticket/review/agent/test_agent.py#L1) | +167 | −0 |
| [`tests/module/ticket/review/diff/test_diff.py`](../../../tests/module/ticket/review/diff/test_diff.py) | Added | [1-71](../../../tests/module/ticket/review/diff/test_diff.py#L1) | +71 | −0 |
| [`tests/module/ticket/review/exception/test_ticket_review_errors.py`](../../../tests/module/ticket/review/exception/test_ticket_review_errors.py) | Added | [1-52](../../../tests/module/ticket/review/exception/test_ticket_review_errors.py#L1) | +52 | −0 |
| [`tests/module/ticket/review/fix/test_fix.py`](../../../tests/module/ticket/review/fix/test_fix.py) | Added | [1-119](../../../tests/module/ticket/review/fix/test_fix.py#L1) | +119 | −0 |
| [`tests/module/ticket/review/note/test_note.py`](../../../tests/module/ticket/review/note/test_note.py) | Added | [1-53](../../../tests/module/ticket/review/note/test_note.py#L1) | +53 | −0 |
| [`tests/module/ticket/review/record/test_record.py`](../../../tests/module/ticket/review/record/test_record.py) | Added | [1-70](../../../tests/module/ticket/review/record/test_record.py#L1) | +70 | −0 |
| [`tests/module/ticket/review/review/helpers.py`](../../../tests/module/ticket/review/review/helpers.py) | Added | [1-76](../../../tests/module/ticket/review/review/helpers.py#L1) | +76 | −0 |
| [`tests/module/ticket/review/review/stand_in_agent.py`](../../../tests/module/ticket/review/review/stand_in_agent.py) | Added | [1-47](../../../tests/module/ticket/review/review/stand_in_agent.py#L1) | +47 | −0 |
| [`tests/module/ticket/review/review/test_confirm.py`](../../../tests/module/ticket/review/review/test_confirm.py) | Added | [1-69](../../../tests/module/ticket/review/review/test_confirm.py#L1) | +69 | −0 |
| [`tests/module/ticket/review/review/test_round.py`](../../../tests/module/ticket/review/review/test_round.py) | Added | [1-58](../../../tests/module/ticket/review/review/test_round.py#L1) | +58 | −0 |
| [`tests/module/ticket/review/review/test_stop.py`](../../../tests/module/ticket/review/review/test_stop.py) | Added | [1-67](../../../tests/module/ticket/review/review/test_stop.py#L1) | +67 | −0 |
| [`tests/module/ticket/run/helpers.py`](../../../tests/module/ticket/run/helpers.py) | Modified | [6-9](../../../tests/module/ticket/run/helpers.py#L6), [13-14](../../../tests/module/ticket/run/helpers.py#L13), [21-23](../../../tests/module/ticket/run/helpers.py#L21), [90-126](../../../tests/module/ticket/run/helpers.py#L90) | +46 | −1 |
| [`tests/module/ticket/run/run/test_push.py`](../../../tests/module/ticket/run/run/test_push.py) | Added | [1-125](../../../tests/module/ticket/run/run/test_push.py#L1) | +125 | −0 |
| [`tests/module/ticket/run/run/test_resume.py`](../../../tests/module/ticket/run/run/test_resume.py) | Modified | [17](../../../tests/module/ticket/run/run/test_resume.py#L17), [82-83](../../../tests/module/ticket/run/run/test_resume.py#L82), [86](../../../tests/module/ticket/run/run/test_resume.py#L86) | +4 | −2 |
| [`tests/module/ticket/run/run/test_waves.py`](../../../tests/module/ticket/run/run/test_waves.py) | Modified | [100](../../../tests/module/ticket/run/run/test_waves.py#L100), [123](../../../tests/module/ticket/run/run/test_waves.py#L123), [126](../../../tests/module/ticket/run/run/test_waves.py#L126), [128-131](../../../tests/module/ticket/run/run/test_waves.py#L128) | +7 | −4 |
| [`tests/module/ticket/run/stand_in_worker.py`](../../../tests/module/ticket/run/stand_in_worker.py) | Modified | [50-51](../../../tests/module/ticket/run/stand_in_worker.py#L50) | +2 | −0 |
| **71 files** | | | **+4101** | **−21** |
<!-- /changes -->

- [`src/hscaffold/model/module/ticket/review/`](../../../src/hscaffold/model/module/ticket/review/enums.py): the models. [`enums.py`](../../../src/hscaffold/model/module/ticket/review/enums.py) holds severity, decision and mode. [`finding.py`](../../../src/hscaffold/model/module/ticket/review/finding/finding.py) is one finding, [`answer.py`](../../../src/hscaffold/model/module/ticket/review/answer/answer.py) the reviewer's verdict, [`record.py`](../../../src/hscaffold/model/module/ticket/review/record/record.py) the saved record, each with its exceptions.
- [`src/hscaffold/module/ticket/review/`](../../../src/hscaffold/module/ticket/review/review.py): the review. [`review.py`](../../../src/hscaffold/module/ticket/review/review.py) is the loop, [`agent.py`](../../../src/hscaffold/module/ticket/review/agent/agent.py) the reviewer call, [`diff.py`](../../../src/hscaffold/module/ticket/review/diff/diff.py) the diff and its fingerprint, [`fix.py`](../../../src/hscaffold/module/ticket/review/fix/fix.py) the fix round, [`record.py`](../../../src/hscaffold/module/ticket/review/record/record.py) the record file, [`note.py`](../../../src/hscaffold/module/ticket/review/note/note.py) the [`REVIEW.md`](REVIEW.md) writer, and [`ticket_review_errors.py`](../../../src/hscaffold/module/ticket/review/exception/ticket_review_errors.py) the errors.
- [`src/hscaffold/module/ticket/push/approval/`](../../../src/hscaffold/module/ticket/push/approval/gate.py): the gate ([`gate.py`](../../../src/hscaffold/module/ticket/push/approval/gate.py)) and its errors ([`ticket_push_errors.py`](../../../src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py)).
- [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py), lines [`180-182`](../../../src/hscaffold/module/ticket/run/run.py#L180-L182), [`198-202`](../../../src/hscaffold/module/ticket/run/run.py#L198-L202) and [`231-236`](../../../src/hscaffold/module/ticket/run/run.py#L231-L236): the run checks the gate, then reviews and awaits.
- [`src/hscaffold/module/ticket/plan/document/document.py`](../../../src/hscaffold/module/ticket/plan/document/document.py), lines [`371-386`](../../../src/hscaffold/module/ticket/plan/document/document.py#L371-L386) and [`557-577`](../../../src/hscaffold/module/ticket/plan/document/document.py#L557-L577): the awaiting and approved lines, and `write_push`.
- [`src/hscaffold/module/ticket/progress/progress.py`](../../../src/hscaffold/module/ticket/progress/progress.py), lines [`237-261`](../../../src/hscaffold/module/ticket/progress/progress.py#L237-L261): the Follow-ups section.
- [`src/hscaffold/conf/templates/ticket/review/`](../../../src/hscaffold/conf/templates/ticket/review/full.md): the prompts [`full.md`](../../../src/hscaffold/conf/templates/ticket/review/full.md) and [`confirm.md`](../../../src/hscaffold/conf/templates/ticket/review/confirm.md), and the note [`note.md`](../../../src/hscaffold/conf/templates/ticket/review/note.md).
- Documentation: [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md), [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) and [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md).
- Tests: [`tests/module/ticket/review/review/`](../../../tests/module/ticket/review/review/test_round.py) (round, confirm, stop), [`tests/module/ticket/push/approval/gate/`](../../../tests/module/ticket/push/approval/gate/test_check.py), [`tests/module/ticket/run/run/test_push.py`](../../../tests/module/ticket/run/run/test_push.py), [`tests/command/ticket/test_run.py`](../../../tests/command/ticket/test_run.py), and the tests of the models, agent, diff, fix, note and record under [`tests/model/module/ticket/review/`](../../../tests/model/module/ticket/review/test_enums.py) and [`tests/module/ticket/review/`](../../../tests/module/ticket/review/agent/test_agent.py). Stand-ins and helpers are [`stand_in_reviewer.py`](../../../tests/module/ticket/review/agent/stand_in_reviewer.py), [`stand_in_agent.py`](../../../tests/module/ticket/review/review/stand_in_agent.py) and [`stand_in_worker.py`](../../../tests/module/ticket/run/stand_in_worker.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/ticket/review tests/module/ticket/push tests/model/module/ticket/review -n 2
uv run pytest tests/module/ticket/run tests/command/ticket tests/module/ticket/progress -n 2
uv run ruff check src tests
uv run mypy src/hscaffold
```

The first two commands show the seven acceptance criteria, the last two the style and the types.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 29730 passed.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [onto develop](tests-evidences/onto-develop.txt): the ticket's own files merged onto origin/develop passed.
- [verdict](tests-evidences/verdict.json): every check passed.
- [plan view](tests-evidences/plan-view.txt), [ticket refs](tests-evidences/ticket-refs.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): clean.
- [planner facts](tests-evidences/planner-facts.md): the facts the plan relied on.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/push/approval/gate.py`](../../../src/hscaffold/module/ticket/push/approval/gate.py) | `_by_agent()` only works when `HSCAFFOLD_AGENT` is set, and no adapter of the engine sets it on the agent processes it starts. Today the only agent refusal that works without it is "approved line found when `await_review` runs". Later, an adapter ticket should set it on every agent process, or the gate should rely on a stronger signal. |
| [`tests/command/ticket/test_run.py`](../../../tests/command/ticket/test_run.py) | The command-level test asserts only a non-zero exit and that no file changed. Also assert that the output contains the `**Push:** 🟡 Awaiting code review` line (checked today only on the exception's cause, in [`tests/module/ticket/run/run/test_push.py`](../../../tests/module/ticket/run/run/test_push.py)). |
| [`src/hscaffold/module/ticket/push/approval/gate.py`](../../../src/hscaffold/module/ticket/push/approval/gate.py) | The gate compares `plan.push()` with the bare strings `"-"` and `"APPROVED"`. A push-state enum read by `TicketPlanFile`, with `match`/`case`, would remove them, and could be shared by plan/fact and start/rule/done. |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | The files-written table says `PushApprovalGate` writes [`PLAN.md`](PLAN.md) "only to void an approval". In fact `await_review` writes the awaiting push line at the end of every completed run. Reword it. |
| [`src/hscaffold/module/ticket/review/review.py`](../../../src/hscaffold/module/ticket/review/review.py) | A confirm review gets the whole current diff of the own files. The recorded `tree` fingerprint is written but never used. A confirm review also accepts any new blocking finding it returns, though its prompt forbids new ones. Later (T5.24), use the saved tree to scope the confirm diff and keep only the findings that match the open ones. |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) | After an approved review, the run does not run the done check again before writing the awaiting line, and it writes no [`EXPLAIN.md`](EXPLAIN.md) or [`IMPLEMENTATION.md`](IMPLEMENTATION.md). The plan records both as outside T5.09's row. Pick them up with T5.10 and T5.24. |
