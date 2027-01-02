# 🎫 T9.80: The open tickets of another harness carried over

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A person can move the open tickets of the bootstrap harness, or of SimpleERP's harness, onto the engine with the `--tickets` option of `hscaffold adopt`, each at the step it had reached.
- A preview shows one line per ticket that is not done, with its stage and next command, and a dry run writes nothing.
- A live run, a ticket that cannot be read or a plan that would not mean the same refuses the whole carry-over.
- After confirmation, the ticket folders and run state are backed up, the plans and run journals are written, and one event is added to each carried ticket. A failed write restores the backups.
- A done ticket is left out. A ticket that neither the board nor Git can settle is listed as not checked and nothing is carried for it.

## 🏗️ How it works

1. **Command:** the command passes the `--tickets` flag to the flow and holds no branch, in [`src/hscaffold/command/adoption/adopt.py:99`](../../../src/hscaffold/command/adoption/adopt.py#L99).
2. **Flow:** with the flag set, the flow runs only the carry-over and skips the scan and the installation, in [`src/hscaffold/module/adoption/flow/flow.py:227`](../../../src/hscaffold/module/adoption/flow/flow.py#L227) and [`src/hscaffold/module/adoption/flow/flow.py:159`](../../../src/hscaffold/module/adoption/flow/flow.py#L159).
3. **Factory:** it builds the runnable, looking up the project tool and the Git host from the project configuration. An adapter that cannot be built is logged and left out, in [`src/hscaffold/module/adoption/ticket/carry/factory/factory.py:123`](../../../src/hscaffold/module/adoption/ticket/carry/factory/factory.py#L123).
4. **Find the other harness:** the reader looks for its script folder, bootstrap first, in [`src/hscaffold/module/adoption/ticket/source/source.py:378`](../../../src/hscaffold/module/adoption/ticket/source/source.py#L378). With none, the run prints one line and exits with a failure, in [`src/hscaffold/module/adoption/ticket/carry/carry.py:357`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L357).
5. **Refuse a live run:** a run counts as live when a file of its run state changed less than 1200 seconds ago, or when the engine's journal ends with a launch or start, in [`src/hscaffold/module/adoption/ticket/live/live.py:84`](../../../src/hscaffold/module/adoption/ticket/live/live.py#L84) and [`src/hscaffold/module/adoption/ticket/live/live.py:102`](../../../src/hscaffold/module/adoption/ticket/live/live.py#L102). A dry run is not refused, in [`src/hscaffold/module/adoption/ticket/carry/carry.py:137`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L137).
6. **Read every ticket:** the reader maps the status lines of each plan, the run state and the progress events to a stage, and refuses anything it does not recognise with the file and line, in [`src/hscaffold/module/adoption/ticket/source/source.py:445`](../../../src/hscaffold/module/adoption/ticket/source/source.py#L445) and [`src/hscaffold/module/adoption/ticket/source/source.py:346`](../../../src/hscaffold/module/adoption/ticket/source/source.py#L346). Done tickets are read too, since doneness is only settled in the next step.
7. **Check done, card and pull request:** the lookup only reads. A ticket is done when the board says so or its folder is on `origin/develop`, and is then dropped, in [`src/hscaffold/module/adoption/ticket/lookup/lookup.py:275`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L275) and [`src/hscaffold/module/adoption/ticket/lookup/lookup.py:195`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L195). An open pull request is matched by its head branch, else by a commit subject, in [`src/hscaffold/module/adoption/ticket/lookup/lookup.py:244`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L244).
8. **Prove the plans:** only the tickets left to carry have their tasks converted into the engine's model and compared field by field, in [`src/hscaffold/module/adoption/ticket/carry/carry.py:367`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L367) and [`src/hscaffold/module/adoption/ticket/plan/plan.py:171`](../../../src/hscaffold/module/adoption/ticket/plan/plan.py#L171).
9. **Preview:** the view writes the title, the count, each ticket, the live runs and the tickets without exactly one card, then the unsettled tickets are named, in [`src/hscaffold/module/adoption/ticket/view/view.py:97`](../../../src/hscaffold/module/adoption/ticket/view/view.py#L97) and [`src/hscaffold/module/adoption/ticket/carry/carry.py:198`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L198).
10. **Confirm:** a dry run stops here. `--yes` is refused in a process started for an agent, otherwise one question is asked, in [`src/hscaffold/module/adoption/ticket/carry/carry.py:379-388`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L379-L388).
11. **Back up and write:** the files are copied first. For each ticket the plan is written in the engine's format with its approval and push lines, then its journal, then one event. Any failure restores the copies and removes the journals of the run, in [`src/hscaffold/module/adoption/ticket/carry/carry.py:288`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L288), [`src/hscaffold/module/adoption/ticket/plan/plan.py:216`](../../../src/hscaffold/module/adoption/ticket/plan/plan.py#L216) and [`src/hscaffold/module/adoption/ticket/journal/journal.py:104`](../../../src/hscaffold/module/adoption/ticket/journal/journal.py#L104).
12. **Report:** the carried and skipped tickets, the duration and the backup folder are shown, in [`src/hscaffold/module/adoption/ticket/carry/carry.py:213`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L213).

```mermaid
sequenceDiagram
    participant Flow as AdoptFlow
    participant Carry as TicketCarry
    participant Reader as TicketSourceReader
    participant Lookup as CarryLookup
    participant Plan as CarriedPlan
    Flow->>Carry: execute
    Carry->>Reader: source, open tickets, read all
    Carry->>Lookup: check done, card, pull request
    Carry->>Plan: convert the tickets left
    Carry->>Carry: preview, confirm, back up
    Carry->>Plan: write the engine plan
    Carry->>Carry: journal, event, report
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/manual/f02-project-adoption.md`](../../../docs/manual/f02-project-adoption.md) | Modified | [98-103](../../../docs/manual/f02-project-adoption.md#L98) | +6 | −0 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [219-226](../../../src/hscaffold/command/README.md#L219), [286](../../../src/hscaffold/command/README.md#L286), [1013](../../../src/hscaffold/command/README.md#L1013), [1076](../../../src/hscaffold/command/README.md#L1076) | +11 | −1 |
| [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py) | Modified | [27](../../../src/hscaffold/command/adoption/adopt.py#L27), [31-33](../../../src/hscaffold/command/adoption/adopt.py#L31), [47](../../../src/hscaffold/command/adoption/adopt.py#L47), [79](../../../src/hscaffold/command/adoption/adopt.py#L79), [81](../../../src/hscaffold/command/adoption/adopt.py#L81), [89](../../../src/hscaffold/command/adoption/adopt.py#L89), [92-100](../../../src/hscaffold/command/adoption/adopt.py#L92), [removed after 101](../../../src/hscaffold/command/adoption/adopt.py#L101) | +17 | −5 |
| [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) | Modified | [529-582](../../../src/hscaffold/model/module/adoption/README.md#L529), [694-701](../../../src/hscaffold/model/module/adoption/README.md#L694) | +62 | −1 |
| [`src/hscaffold/model/module/adoption/ticket/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/ticket/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/carried/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/carried/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/ticket/carried/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/carried/carried.py`](../../../src/hscaffold/model/module/adoption/ticket/carried/carried.py) | Added | [1-350](../../../src/hscaffold/model/module/adoption/ticket/carried/carried.py#L1) | +350 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/carried/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/carried/exception/__init__.py) | Added | [1-37](../../../src/hscaffold/model/module/adoption/ticket/carried/exception/__init__.py#L1) | +37 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/carried/exception/carried_ticket_exceptions.py`](../../../src/hscaffold/model/module/adoption/ticket/carried/exception/carried_ticket_exceptions.py) | Added | [1-63](../../../src/hscaffold/model/module/adoption/ticket/carried/exception/carried_ticket_exceptions.py#L1) | +63 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/enums.py`](../../../src/hscaffold/model/module/adoption/ticket/enums.py) | Added | [1-72](../../../src/hscaffold/model/module/adoption/ticket/enums.py#L1) | +72 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/live/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/live/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/ticket/live/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/live/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/live/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/adoption/ticket/live/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/live/exception/live_run_exceptions.py`](../../../src/hscaffold/model/module/adoption/ticket/live/exception/live_run_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/adoption/ticket/live/exception/live_run_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/live/live.py`](../../../src/hscaffold/model/module/adoption/ticket/live/live.py) | Added | [1-119](../../../src/hscaffold/model/module/adoption/ticket/live/live.py#L1) | +119 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/preview/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/preview/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/ticket/preview/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/preview/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/preview/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/ticket/preview/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/preview/exception/carry_preview_exceptions.py`](../../../src/hscaffold/model/module/adoption/ticket/preview/exception/carry_preview_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/adoption/ticket/preview/exception/carry_preview_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/preview/preview.py`](../../../src/hscaffold/model/module/adoption/ticket/preview/preview.py) | Added | [1-134](../../../src/hscaffold/model/module/adoption/ticket/preview/preview.py#L1) | +134 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/report/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/report/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/ticket/report/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/report/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/report/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/adoption/ticket/report/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/report/exception/carry_report_exceptions.py`](../../../src/hscaffold/model/module/adoption/ticket/report/exception/carry_report_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/adoption/ticket/report/exception/carry_report_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/report/report.py`](../../../src/hscaffold/model/module/adoption/ticket/report/report.py) | Added | [1-116](../../../src/hscaffold/model/module/adoption/ticket/report/report.py#L1) | +116 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/task/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/task/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/ticket/task/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/task/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/ticket/task/exception/__init__.py) | Added | [1-11](../../../src/hscaffold/model/module/adoption/ticket/task/exception/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/task/exception/carried_task_exceptions.py`](../../../src/hscaffold/model/module/adoption/ticket/task/exception/carried_task_exceptions.py) | Added | [1-11](../../../src/hscaffold/model/module/adoption/ticket/task/exception/carried_task_exceptions.py#L1) | +11 | −0 |
| [`src/hscaffold/model/module/adoption/ticket/task/task.py`](../../../src/hscaffold/model/module/adoption/ticket/task/task.py) | Added | [1-61](../../../src/hscaffold/model/module/adoption/ticket/task/task.py#L1) | +61 | −0 |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Modified | [795-893](../../../src/hscaffold/module/adoption/README.md#L795), [1043-1052](../../../src/hscaffold/module/adoption/README.md#L1043) | +109 | −1 |
| [`src/hscaffold/module/adoption/flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py) | Modified | [26](../../../src/hscaffold/module/adoption/flow/flow.py#L26), [47](../../../src/hscaffold/module/adoption/flow/flow.py#L47), [53-54](../../../src/hscaffold/module/adoption/flow/flow.py#L53), [79](../../../src/hscaffold/module/adoption/flow/flow.py#L79), [93](../../../src/hscaffold/module/adoption/flow/flow.py#L93), [103](../../../src/hscaffold/module/adoption/flow/flow.py#L103), [159-169](../../../src/hscaffold/module/adoption/flow/flow.py#L159), [216](../../../src/hscaffold/module/adoption/flow/flow.py#L216), [219](../../../src/hscaffold/module/adoption/flow/flow.py#L219), [222-223](../../../src/hscaffold/module/adoption/flow/flow.py#L222), [227-228](../../../src/hscaffold/module/adoption/flow/flow.py#L227) | +24 | −4 |
| [`src/hscaffold/module/adoption/ticket/__init__.py`](../../../src/hscaffold/module/adoption/ticket/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/carry/__init__.py`](../../../src/hscaffold/module/adoption/ticket/carry/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/carry/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/carry/carry.py`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py) | Added | [1-394](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L1) | +394 | −0 |
| [`src/hscaffold/module/adoption/ticket/carry/factory/__init__.py`](../../../src/hscaffold/module/adoption/ticket/carry/factory/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/carry/factory/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/carry/factory/factory.py`](../../../src/hscaffold/module/adoption/ticket/carry/factory/factory.py) | Added | [1-140](../../../src/hscaffold/module/adoption/ticket/carry/factory/factory.py#L1) | +140 | −0 |
| [`src/hscaffold/module/adoption/ticket/exception/__init__.py`](../../../src/hscaffold/module/adoption/ticket/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/module/adoption/ticket/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/module/adoption/ticket/exception/carry_errors.py`](../../../src/hscaffold/module/adoption/ticket/exception/carry_errors.py) | Added | [1-68](../../../src/hscaffold/module/adoption/ticket/exception/carry_errors.py#L1) | +68 | −0 |
| [`src/hscaffold/module/adoption/ticket/journal/__init__.py`](../../../src/hscaffold/module/adoption/ticket/journal/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/journal/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/journal/journal.py`](../../../src/hscaffold/module/adoption/ticket/journal/journal.py) | Added | [1-159](../../../src/hscaffold/module/adoption/ticket/journal/journal.py#L1) | +159 | −0 |
| [`src/hscaffold/module/adoption/ticket/live/__init__.py`](../../../src/hscaffold/module/adoption/ticket/live/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/live/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/live/live.py`](../../../src/hscaffold/module/adoption/ticket/live/live.py) | Added | [1-148](../../../src/hscaffold/module/adoption/ticket/live/live.py#L1) | +148 | −0 |
| [`src/hscaffold/module/adoption/ticket/lookup/__init__.py`](../../../src/hscaffold/module/adoption/ticket/lookup/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/lookup/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/lookup/lookup.py`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py) | Added | [1-298](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L1) | +298 | −0 |
| [`src/hscaffold/module/adoption/ticket/plan/__init__.py`](../../../src/hscaffold/module/adoption/ticket/plan/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/plan/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/plan/plan.py`](../../../src/hscaffold/module/adoption/ticket/plan/plan.py) | Added | [1-251](../../../src/hscaffold/module/adoption/ticket/plan/plan.py#L1) | +251 | −0 |
| [`src/hscaffold/module/adoption/ticket/source/__init__.py`](../../../src/hscaffold/module/adoption/ticket/source/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/source/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/source/source.py`](../../../src/hscaffold/module/adoption/ticket/source/source.py) | Added | [1-512](../../../src/hscaffold/module/adoption/ticket/source/source.py#L1) | +512 | −0 |
| [`src/hscaffold/module/adoption/ticket/view/__init__.py`](../../../src/hscaffold/module/adoption/ticket/view/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/ticket/view/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/ticket/view/view.py`](../../../src/hscaffold/module/adoption/ticket/view/view.py) | Added | [1-159](../../../src/hscaffold/module/adoption/ticket/view/view.py#L1) | +159 | −0 |
| [`tests/command/adoption/test_ticket.py`](../../../tests/command/adoption/test_ticket.py) | Added | [1-50](../../../tests/command/adoption/test_ticket.py#L1) | +50 | −0 |
| [`tests/model/module/adoption/ticket/carried/test_carried.py`](../../../tests/model/module/adoption/ticket/carried/test_carried.py) | Added | [1-200](../../../tests/model/module/adoption/ticket/carried/test_carried.py#L1) | +200 | −0 |
| [`tests/model/module/adoption/ticket/live/test_live.py`](../../../tests/model/module/adoption/ticket/live/test_live.py) | Added | [1-112](../../../tests/model/module/adoption/ticket/live/test_live.py#L1) | +112 | −0 |
| [`tests/model/module/adoption/ticket/preview/test_preview.py`](../../../tests/model/module/adoption/ticket/preview/test_preview.py) | Added | [1-106](../../../tests/model/module/adoption/ticket/preview/test_preview.py#L1) | +106 | −0 |
| [`tests/model/module/adoption/ticket/report/test_report.py`](../../../tests/model/module/adoption/ticket/report/test_report.py) | Added | [1-84](../../../tests/model/module/adoption/ticket/report/test_report.py#L1) | +84 | −0 |
| [`tests/model/module/adoption/ticket/task/test_task.py`](../../../tests/model/module/adoption/ticket/task/test_task.py) | Added | [1-71](../../../tests/model/module/adoption/ticket/task/test_task.py#L1) | +71 | −0 |
| [`tests/model/module/adoption/ticket/test_enums.py`](../../../tests/model/module/adoption/ticket/test_enums.py) | Added | [1-42](../../../tests/model/module/adoption/ticket/test_enums.py#L1) | +42 | −0 |
| [`tests/module/adoption/flow/ticket/test_ticket.py`](../../../tests/module/adoption/flow/ticket/test_ticket.py) | Added | [1-127](../../../tests/module/adoption/flow/ticket/test_ticket.py#L1) | +127 | −0 |
| [`tests/module/adoption/ticket/carry/carry/helpers.py`](../../../tests/module/adoption/ticket/carry/carry/helpers.py) | Added | [1-247](../../../tests/module/adoption/ticket/carry/carry/helpers.py#L1) | +247 | −0 |
| [`tests/module/adoption/ticket/carry/carry/test_carry.py`](../../../tests/module/adoption/ticket/carry/carry/test_carry.py) | Added | [1-282](../../../tests/module/adoption/ticket/carry/carry/test_carry.py#L1) | +282 | −0 |
| [`tests/module/adoption/ticket/carry/carry/test_failure.py`](../../../tests/module/adoption/ticket/carry/carry/test_failure.py) | Added | [1-43](../../../tests/module/adoption/ticket/carry/carry/test_failure.py#L1) | +43 | −0 |
| [`tests/module/adoption/ticket/carry/carry/test_preview.py`](../../../tests/module/adoption/ticket/carry/carry/test_preview.py) | Added | [1-120](../../../tests/module/adoption/ticket/carry/carry/test_preview.py#L1) | +120 | −0 |
| [`tests/module/adoption/ticket/carry/carry/test_refusal.py`](../../../tests/module/adoption/ticket/carry/carry/test_refusal.py) | Added | [1-101](../../../tests/module/adoption/ticket/carry/carry/test_refusal.py#L1) | +101 | −0 |
| [`tests/module/adoption/ticket/carry/factory/test_factory.py`](../../../tests/module/adoption/ticket/carry/factory/test_factory.py) | Added | [1-74](../../../tests/module/adoption/ticket/carry/factory/test_factory.py#L1) | +74 | −0 |
| [`tests/module/adoption/ticket/carry/stand_in_board.py`](../../../tests/module/adoption/ticket/carry/stand_in_board.py) | Added | [1-111](../../../tests/module/adoption/ticket/carry/stand_in_board.py#L1) | +111 | −0 |
| [`tests/module/adoption/ticket/exception/test_carry_errors.py`](../../../tests/module/adoption/ticket/exception/test_carry_errors.py) | Added | [1-56](../../../tests/module/adoption/ticket/exception/test_carry_errors.py#L1) | +56 | −0 |
| [`tests/module/adoption/ticket/journal/test_journal.py`](../../../tests/module/adoption/ticket/journal/test_journal.py) | Added | [1-192](../../../tests/module/adoption/ticket/journal/test_journal.py#L1) | +192 | −0 |
| [`tests/module/adoption/ticket/live/test_live.py`](../../../tests/module/adoption/ticket/live/test_live.py) | Added | [1-104](../../../tests/module/adoption/ticket/live/test_live.py#L1) | +104 | −0 |
| [`tests/module/adoption/ticket/lookup/stand_in_board.py`](../../../tests/module/adoption/ticket/lookup/stand_in_board.py) | Added | [1-119](../../../tests/module/adoption/ticket/lookup/stand_in_board.py#L1) | +119 | −0 |
| [`tests/module/adoption/ticket/lookup/stand_in_host.py`](../../../tests/module/adoption/ticket/lookup/stand_in_host.py) | Added | [1-141](../../../tests/module/adoption/ticket/lookup/stand_in_host.py#L1) | +141 | −0 |
| [`tests/module/adoption/ticket/lookup/test_lookup.py`](../../../tests/module/adoption/ticket/lookup/test_lookup.py) | Added | [1-414](../../../tests/module/adoption/ticket/lookup/test_lookup.py#L1) | +414 | −0 |
| [`tests/module/adoption/ticket/plan/test_plan.py`](../../../tests/module/adoption/ticket/plan/test_plan.py) | Added | [1-165](../../../tests/module/adoption/ticket/plan/test_plan.py#L1) | +165 | −0 |
| [`tests/module/adoption/ticket/source/test_source.py`](../../../tests/module/adoption/ticket/source/test_source.py) | Added | [1-351](../../../tests/module/adoption/ticket/source/test_source.py#L1) | +351 | −0 |
| [`tests/module/adoption/ticket/view/test_view.py`](../../../tests/module/adoption/ticket/view/test_view.py) | Added | [1-226](../../../tests/module/adoption/ticket/view/test_view.py#L1) | +226 | −0 |
| **71 files** | | | **+7030** | **−12** |
<!-- /changes -->

- [`docs/manual/f02-project-adoption.md`](../../../docs/manual/f02-project-adoption.md), lines [`99-103`](../../../docs/manual/f02-project-adoption.md#L99-L103): the manual documents the new option, which the manual help coverage test requires.
- [`src/hscaffold/command/adoption/adopt.py`](../../../src/hscaffold/command/adoption/adopt.py), lines [`70-102`](../../../src/hscaffold/command/adoption/adopt.py#L70-L102), and [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), lines [`219-226`](../../../src/hscaffold/command/README.md#L219-L226): the `--tickets` option and its description.
- [`src/hscaffold/module/adoption/flow/flow.py`](../../../src/hscaffold/module/adoption/flow/flow.py), lines [`159-168`](../../../src/hscaffold/module/adoption/flow/flow.py#L159-L168): the flow runs the carry-over alone.
- [`src/hscaffold/module/adoption/ticket/carry/carry.py`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py), lines [`343-390`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L343-L390), and [`src/hscaffold/module/adoption/ticket/carry/factory/factory.py`](../../../src/hscaffold/module/adoption/ticket/carry/factory/factory.py): the runnable that orders the steps, and its factory.
- [`src/hscaffold/module/adoption/ticket/source/source.py`](../../../src/hscaffold/module/adoption/ticket/source/source.py), lines [`445-499`](../../../src/hscaffold/module/adoption/ticket/source/source.py#L445-L499): reads the other harness from files only.
- [`src/hscaffold/module/adoption/ticket/live/live.py`](../../../src/hscaffold/module/adoption/ticket/live/live.py): tells which runs are live.
- [`src/hscaffold/module/adoption/ticket/lookup/lookup.py`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py), lines [`101-136`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L101-L136): the done check, the card and the pull request.
- [`src/hscaffold/module/adoption/ticket/plan/plan.py`](../../../src/hscaffold/module/adoption/ticket/plan/plan.py), lines [`189-214`](../../../src/hscaffold/module/adoption/ticket/plan/plan.py#L189-L214): the meaning check and the engine-format plan.
- [`src/hscaffold/module/adoption/ticket/journal/journal.py`](../../../src/hscaffold/module/adoption/ticket/journal/journal.py): the journals of started tickets, never changing an existing one.
- [`src/hscaffold/module/adoption/ticket/view/view.py`](../../../src/hscaffold/module/adoption/ticket/view/view.py): the terminal preview and report.
- [`src/hscaffold/module/adoption/ticket/exception/carry_errors.py`](../../../src/hscaffold/module/adoption/ticket/exception/carry_errors.py): the carry errors, all with the failure exit code.
- [`src/hscaffold/model/module/adoption/ticket/carried/carried.py`](../../../src/hscaffold/model/module/adoption/ticket/carried/carried.py), lines [`314-334`](../../../src/hscaffold/model/module/adoption/ticket/carried/carried.py#L314-L334), and [`src/hscaffold/model/module/adoption/ticket/enums.py`](../../../src/hscaffold/model/module/adoption/ticket/enums.py): the carried ticket and its enums, `DoneCheck` among them.
- [`src/hscaffold/model/module/adoption/ticket/task/task.py`](../../../src/hscaffold/model/module/adoption/ticket/task/task.py), [`src/hscaffold/model/module/adoption/ticket/live/live.py`](../../../src/hscaffold/model/module/adoption/ticket/live/live.py), [`src/hscaffold/model/module/adoption/ticket/preview/preview.py`](../../../src/hscaffold/model/module/adoption/ticket/preview/preview.py) and [`src/hscaffold/model/module/adoption/ticket/report/report.py`](../../../src/hscaffold/model/module/adoption/ticket/report/report.py): the other models of the carry-over, each with its exceptions.
- [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md), lines [`795-853`](../../../src/hscaffold/module/adoption/README.md#L795-L853), and [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md), lines [`536-580`](../../../src/hscaffold/model/module/adoption/README.md#L536-L580): the run steps and the models.
- Tests: [`tests/module/adoption/ticket/carry/carry/test_carry.py`](../../../tests/module/adoption/ticket/carry/carry/test_carry.py), [`tests/module/adoption/ticket/carry/carry/test_preview.py`](../../../tests/module/adoption/ticket/carry/carry/test_preview.py), [`tests/module/adoption/ticket/carry/carry/test_refusal.py`](../../../tests/module/adoption/ticket/carry/carry/test_refusal.py) and [`tests/module/adoption/ticket/carry/carry/test_failure.py`](../../../tests/module/adoption/ticket/carry/carry/test_failure.py) run the acceptance criteria on a sample repository built by [`tests/module/adoption/ticket/carry/carry/helpers.py`](../../../tests/module/adoption/ticket/carry/carry/helpers.py). The other tests mirror the source folder by folder.

## 🧪 How to test it

```bash
uv run pytest tests/module/adoption -n 2
uv run pytest tests/model/module/adoption -n 2
uv run pytest tests/command/adoption -n 2
uv run pytest tests/convention -n 2
uv run hscaffold adopt --tickets --dry-run
```

The tests cover the behaviour above and the convention rules. The last command, run in a project that holds another harness, shows the preview and writes nothing.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 63981 passed, 88 skipped, 38 xfailed.
- [mypy](tests-evidences/mypy.txt): no issues found in 9598 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): the two READMEs of the last selected run are formatted.
- [ticket refs](tests-evidences/ticket-refs.txt): passed.
- [plan view](tests-evidences/plan-view.txt): passed.
- [onto develop](tests-evidences/onto-develop.txt): checked on a commit that holds `origin/develop`.
- [verdict](tests-evidences/verdict.json): passed. The last run was a selected run on the two changed READMEs.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/adoption/ticket/lookup/lookup.py`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py) | `_git_done` starts one `git ls-tree` per ticket folder, one at a time. A source project with hundreds of merged ticket folders starts hundreds of git processes. A single `git ls-tree` of the whole ticket folder on `origin/develop`, read once, would answer for every ticket. |
| [`src/hscaffold/module/adoption/ticket/lookup/lookup.py`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py) | When the head of a `feature/tickets` pull request was never fetched, `_subjects` returns nothing. A `PUSH_APPROVED` ticket inside it is then carried, and the engine would finish it a second time. Match also on `PullRequest.title`, which the host returns, or report such a pull request as unmatched in the preview. The earlier finding asked for the title or the commit, so the commit alone is acceptable. |
| [`src/hscaffold/module/adoption/ticket/lookup/lookup.py`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py), [`src/hscaffold/module/adoption/ticket/source/source.py`](../../../src/hscaffold/module/adoption/ticket/source/source.py) | `TICKETS_FOLDER` is now declared in both `TicketSourceReader` and `CarryLookup`, and `DEVELOP_REF` hard-codes `origin/develop`. Read the folder from the reader, or from one shared constant, so the two cannot drift. |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | At the end of run step 3, "carried by nothing" reads oddly. Write it as the code's own `NOT_CHECKED_LINE` puts it: "nothing is carried for it". |

The engine's [`PullRequest`](../../../src/hscaffold/model/extension/adapter/git/pull/request/request.py#L29-L46) model has no title field today, so matching on the title (second row) would also need that field.
