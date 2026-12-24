# 🎫 T6.12: Everyone's work in progress

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold board --team` shows each active person of the team with their claimed tickets, state, claim age, idle time left and worktree or pull request.
- It then lists the plans and pushes waiting for an approval, with who may give it, and the Ready tickets nobody holds that the start rule accepts.
- `--person <id>` shows one person, `--json` prints the same data as kebab-case JSON, and plain and narrow forms carry the same information as the rich one.
- A project with no team section gets the usual board and a line saying that no people are named.
- It writes no tracked file: nothing is claimed, moved or approved.

## 🏗️ How it works

```mermaid
flowchart TD
    command[ShowCommand.show] --> entry[TeamActivityView.entry]
    entry -->|no team option| board[BoardView.entry]
    entry -->|team or person| show[TeamActivityView.show]
    show --> screen[BoardView.screen]
    show --> people[ActivityScreenBuilder.people]
    show --> approvals[WaitingApprovals.lines]
    show --> start[UnclaimedTickets.tickets]
    people --> model[ActivityScreen]
    approvals --> model
    start --> model
    model --> output[JSON or ActivityScreenView]
```

1. **The command:** `board` takes `--team` and `--person` and hands everything to the flow, holding no logic, in [`src/hscaffold/command/board/show/show.py:103-105`](../../../src/hscaffold/command/board/show/show.py#L103-L105).
2. **The entry point:** a sub-command is left alone. Without either team option the plain board runs as before. Otherwise the team screen runs and its exit code ends the command, in [`src/hscaffold/module/board/activity/activity.py:152-161`](../../../src/hscaffold/module/board/activity/activity.py#L152-L161).
3. **No team:** with no team section the board is shown, followed (unless `--json`) by the no-people line, in [`src/hscaffold/module/board/activity/activity.py:186-192`](../../../src/hscaffold/module/board/activity/activity.py#L186-L192).
4. **Unknown person:** an id that is no active person is refused with the usage exit code, in [`src/hscaffold/module/board/activity/activity.py:193-196`](../../../src/hscaffold/module/board/activity/activity.py#L193-L196).
5. **The board data:** the new `BoardView.screen()` reads the roadmap, cache or tool, links and advice without printing them, in [`src/hscaffold/module/board/view/view.py:228`](../../../src/hscaffold/module/board/view/view.py#L228). `show()` now prints what it returns, in [`src/hscaffold/module/board/view/view.py:298`](../../../src/hscaffold/module/board/view/view.py#L298).
6. **Unreadable board:** when the data comes only from the files (no cache and no live tool), the error line is printed and the command fails, in [`src/hscaffold/module/board/activity/activity.py:201-204`](../../../src/hscaffold/module/board/activity/activity.py#L201-L204).
7. **Claims:** the claims file is read, and an unreadable one gives an empty register with a warning, in [`src/hscaffold/module/board/activity/activity.py:109-121`](../../../src/hscaffold/module/board/activity/activity.py#L109-L121).
8. **People:** live claims are indexed by ticket, done tickets are skipped, each ticket goes under its active holder or into the unknown lines, and one block is built per active person in team order, in [`src/hscaffold/module/board/activity/screen/screen.py:140-163`](../../../src/hscaffold/module/board/activity/screen/screen.py#L140-L163).
9. **Idle time:** the time left is given only from half of the idle days, never in review or with a pull request, and never when the idle time is 0, in [`src/hscaffold/module/board/activity/screen/screen.py:79-92`](../../../src/hscaffold/module/board/activity/screen/screen.py#L79-L92).
10. **Approvals:** for each ticket not done, its plan file says whether the plan or the push waits, in [`src/hscaffold/module/board/activity/approval/approval.py:62-73`](../../../src/hscaffold/module/board/activity/approval/approval.py#L62-L73). The approving roles and active holders come from the team configuration, in [`src/hscaffold/module/board/activity/approval/approval.py:103-106`](../../../src/hscaffold/module/board/activity/approval/approval.py#L103-L106).
11. **May start:** Ready tickets with no assignee and a roadmap row are judged by a start rule built without the team condition, in [`src/hscaffold/module/board/activity/start/start.py:57-67`](../../../src/hscaffold/module/board/activity/start/start.py#L57-L67) and [`src/hscaffold/module/board/activity/start/start.py:107-115`](../../../src/hscaffold/module/board/activity/start/start.py#L107-L115).
12. **Output:** everything becomes one `ActivityScreen`, printed as JSON or by the view, in [`src/hscaffold/module/board/activity/activity.py:212-230`](../../../src/hscaffold/module/board/activity/activity.py#L212-L230).
13. **The view:** header, warnings, people, approvals and unclaimed tickets, in that order, in [`src/hscaffold/core/terminal/output/view/activity/activity.py:279-290`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L279-L290). Under 80 columns a claim's cells go on a second line, in [`src/hscaffold/core/terminal/output/view/activity/activity.py:193-201`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L193-L201).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [876](../../../src/hscaffold/command/README.md#L876), [1004-1005](../../../src/hscaffold/command/README.md#L1004), [1135-1142](../../../src/hscaffold/command/README.md#L1135) | +11 | −0 |
| [`src/hscaffold/command/board/show/show.py`](../../../src/hscaffold/command/board/show/show.py) | Modified | [12](../../../src/hscaffold/command/board/show/show.py#L12), [16](../../../src/hscaffold/command/board/show/show.py#L16), [25-26](../../../src/hscaffold/command/board/show/show.py#L25), [38-41](../../../src/hscaffold/command/board/show/show.py#L38), [80-81](../../../src/hscaffold/command/board/show/show.py#L80), [83](../../../src/hscaffold/command/board/show/show.py#L83), [91-92](../../../src/hscaffold/command/board/show/show.py#L91), [94-105](../../../src/hscaffold/command/board/show/show.py#L94) | +25 | −5 |
| [`src/hscaffold/core/terminal/README.md`](../../../src/hscaffold/core/terminal/README.md) | Modified | [264-289](../../../src/hscaffold/core/terminal/README.md#L264), [324](../../../src/hscaffold/core/terminal/README.md#L324) | +27 | −0 |
| [`src/hscaffold/core/terminal/output/view/activity/__init__.py`](../../../src/hscaffold/core/terminal/output/view/activity/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/terminal/output/view/activity/activity.py`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py) | Added | [1-294](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L1) | +294 | −0 |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | Modified | [456-476](../../../src/hscaffold/model/module/board/README.md#L456), [491-496](../../../src/hscaffold/model/module/board/README.md#L491) | +27 | −0 |
| [`src/hscaffold/model/module/board/activity/__init__.py`](../../../src/hscaffold/model/module/board/activity/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/activity/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/activity/approval/__init__.py`](../../../src/hscaffold/model/module/board/activity/approval/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/activity/approval/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/activity/approval/approval.py`](../../../src/hscaffold/model/module/board/activity/approval/approval.py) | Added | [1-170](../../../src/hscaffold/model/module/board/activity/approval/approval.py#L1) | +170 | −0 |
| [`src/hscaffold/model/module/board/activity/approval/exception/__init__.py`](../../../src/hscaffold/model/module/board/activity/approval/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/board/activity/approval/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/board/activity/approval/exception/activity_approval_line_exceptions.py`](../../../src/hscaffold/model/module/board/activity/approval/exception/activity_approval_line_exceptions.py) | Added | [1-28](../../../src/hscaffold/model/module/board/activity/approval/exception/activity_approval_line_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/model/module/board/activity/person/__init__.py`](../../../src/hscaffold/model/module/board/activity/person/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/activity/person/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/activity/person/exception/__init__.py`](../../../src/hscaffold/model/module/board/activity/person/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/board/activity/person/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/board/activity/person/exception/activity_person_block_exceptions.py`](../../../src/hscaffold/model/module/board/activity/person/exception/activity_person_block_exceptions.py) | Added | [1-28](../../../src/hscaffold/model/module/board/activity/person/exception/activity_person_block_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/model/module/board/activity/person/person.py`](../../../src/hscaffold/model/module/board/activity/person/person.py) | Added | [1-162](../../../src/hscaffold/model/module/board/activity/person/person.py#L1) | +162 | −0 |
| [`src/hscaffold/model/module/board/activity/screen/__init__.py`](../../../src/hscaffold/model/module/board/activity/screen/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/activity/screen/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/activity/screen/exception/__init__.py`](../../../src/hscaffold/model/module/board/activity/screen/exception/__init__.py) | Added | [1-33](../../../src/hscaffold/model/module/board/activity/screen/exception/__init__.py#L1) | +33 | −0 |
| [`src/hscaffold/model/module/board/activity/screen/exception/activity_screen_exceptions.py`](../../../src/hscaffold/model/module/board/activity/screen/exception/activity_screen_exceptions.py) | Added | [1-56](../../../src/hscaffold/model/module/board/activity/screen/exception/activity_screen_exceptions.py#L1) | +56 | −0 |
| [`src/hscaffold/model/module/board/activity/screen/screen.py`](../../../src/hscaffold/model/module/board/activity/screen/screen.py) | Added | [1-362](../../../src/hscaffold/model/module/board/activity/screen/screen.py#L1) | +362 | −0 |
| [`src/hscaffold/model/module/board/activity/ticket/__init__.py`](../../../src/hscaffold/model/module/board/activity/ticket/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/activity/ticket/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/activity/ticket/exception/__init__.py`](../../../src/hscaffold/model/module/board/activity/ticket/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/board/activity/ticket/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/board/activity/ticket/exception/activity_ticket_line_exceptions.py`](../../../src/hscaffold/model/module/board/activity/ticket/exception/activity_ticket_line_exceptions.py) | Added | [1-32](../../../src/hscaffold/model/module/board/activity/ticket/exception/activity_ticket_line_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/model/module/board/activity/ticket/ticket.py`](../../../src/hscaffold/model/module/board/activity/ticket/ticket.py) | Added | [1-210](../../../src/hscaffold/model/module/board/activity/ticket/ticket.py#L1) | +210 | −0 |
| [`src/hscaffold/model/module/board/activity/unknown/__init__.py`](../../../src/hscaffold/model/module/board/activity/unknown/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/activity/unknown/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/activity/unknown/exception/__init__.py`](../../../src/hscaffold/model/module/board/activity/unknown/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/board/activity/unknown/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/board/activity/unknown/exception/activity_unknown_line_exceptions.py`](../../../src/hscaffold/model/module/board/activity/unknown/exception/activity_unknown_line_exceptions.py) | Added | [1-16](../../../src/hscaffold/model/module/board/activity/unknown/exception/activity_unknown_line_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/model/module/board/activity/unknown/unknown.py`](../../../src/hscaffold/model/module/board/activity/unknown/unknown.py) | Added | [1-94](../../../src/hscaffold/model/module/board/activity/unknown/unknown.py#L1) | +94 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [26](../../../src/hscaffold/module/board/README.md#L26), [37](../../../src/hscaffold/module/board/README.md#L37), [72](../../../src/hscaffold/module/board/README.md#L72), [799-858](../../../src/hscaffold/module/board/README.md#L799), [873-877](../../../src/hscaffold/module/board/README.md#L873) | +68 | −2 |
| [`src/hscaffold/module/board/activity/__init__.py`](../../../src/hscaffold/module/board/activity/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/activity/activity.py`](../../../src/hscaffold/module/board/activity/activity.py) | Added | [1-230](../../../src/hscaffold/module/board/activity/activity.py#L1) | +230 | −0 |
| [`src/hscaffold/module/board/activity/approval/__init__.py`](../../../src/hscaffold/module/board/activity/approval/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/activity/approval/approval.py`](../../../src/hscaffold/module/board/activity/approval/approval.py) | Added | [1-136](../../../src/hscaffold/module/board/activity/approval/approval.py#L1) | +136 | −0 |
| [`src/hscaffold/module/board/activity/screen/__init__.py`](../../../src/hscaffold/module/board/activity/screen/__init__.py) | Added | [1](../../../src/hscaffold/module/board/activity/screen/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/activity/screen/screen.py`](../../../src/hscaffold/module/board/activity/screen/screen.py) | Added | [1-163](../../../src/hscaffold/module/board/activity/screen/screen.py#L1) | +163 | −0 |
| [`src/hscaffold/module/board/activity/start/__init__.py`](../../../src/hscaffold/module/board/activity/start/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/activity/start/start.py`](../../../src/hscaffold/module/board/activity/start/start.py) | Added | [1-117](../../../src/hscaffold/module/board/activity/start/start.py#L1) | +117 | −0 |
| [`src/hscaffold/module/board/view/view.py`](../../../src/hscaffold/module/board/view/view.py) | Modified | [228-229](../../../src/hscaffold/module/board/view/view.py#L228), [233](../../../src/hscaffold/module/board/view/view.py#L233), [236-241](../../../src/hscaffold/module/board/view/view.py#L236), [244](../../../src/hscaffold/module/board/view/view.py#L244), [252](../../../src/hscaffold/module/board/view/view.py#L252), [257](../../../src/hscaffold/module/board/view/view.py#L257), [283](../../../src/hscaffold/module/board/view/view.py#L283), [285](../../../src/hscaffold/module/board/view/view.py#L285), [295-316](../../../src/hscaffold/module/board/view/view.py#L295), [318](../../../src/hscaffold/module/board/view/view.py#L318), [320-322](../../../src/hscaffold/module/board/view/view.py#L320) | +40 | −15 |
| [`tests/command/board/show/test_team.py`](../../../tests/command/board/show/test_team.py) | Added | [1-183](../../../tests/command/board/show/test_team.py#L1) | +183 | −0 |
| [`tests/core/terminal/output/view/activity/activity/helpers.py`](../../../tests/core/terminal/output/view/activity/activity/helpers.py) | Added | [1-210](../../../tests/core/terminal/output/view/activity/activity/helpers.py#L1) | +210 | −0 |
| [`tests/core/terminal/output/view/activity/activity/test_narrow.py`](../../../tests/core/terminal/output/view/activity/activity/test_narrow.py) | Added | [1-59](../../../tests/core/terminal/output/view/activity/activity/test_narrow.py#L1) | +59 | −0 |
| [`tests/core/terminal/output/view/activity/activity/test_plain.py`](../../../tests/core/terminal/output/view/activity/activity/test_plain.py) | Added | [1-135](../../../tests/core/terminal/output/view/activity/activity/test_plain.py#L1) | +135 | −0 |
| [`tests/core/terminal/output/view/activity/activity/test_rich.py`](../../../tests/core/terminal/output/view/activity/activity/test_rich.py) | Added | [1-65](../../../tests/core/terminal/output/view/activity/activity/test_rich.py#L1) | +65 | −0 |
| [`tests/core/terminal/output/view/activity/activity/test_snapshot.py`](../../../tests/core/terminal/output/view/activity/activity/test_snapshot.py) | Added | [1-20](../../../tests/core/terminal/output/view/activity/activity/test_snapshot.py#L1) | +20 | −0 |
| [`tests/model/module/board/activity/approval/test_approval.py`](../../../tests/model/module/board/activity/approval/test_approval.py) | Added | [1-112](../../../tests/model/module/board/activity/approval/test_approval.py#L1) | +112 | −0 |
| [`tests/model/module/board/activity/person/test_person.py`](../../../tests/model/module/board/activity/person/test_person.py) | Added | [1-105](../../../tests/model/module/board/activity/person/test_person.py#L1) | +105 | −0 |
| [`tests/model/module/board/activity/screen/test_screen.py`](../../../tests/model/module/board/activity/screen/test_screen.py) | Added | [1-216](../../../tests/model/module/board/activity/screen/test_screen.py#L1) | +216 | −0 |
| [`tests/model/module/board/activity/ticket/test_ticket.py`](../../../tests/model/module/board/activity/ticket/test_ticket.py) | Added | [1-131](../../../tests/model/module/board/activity/ticket/test_ticket.py#L1) | +131 | −0 |
| [`tests/model/module/board/activity/unknown/test_unknown.py`](../../../tests/model/module/board/activity/unknown/test_unknown.py) | Added | [1-79](../../../tests/model/module/board/activity/unknown/test_unknown.py#L1) | +79 | −0 |
| [`tests/module/board/activity/activity/conftest.py`](../../../tests/module/board/activity/activity/conftest.py) | Added | [1-17](../../../tests/module/board/activity/activity/conftest.py#L1) | +17 | −0 |
| [`tests/module/board/activity/activity/helpers.py`](../../../tests/module/board/activity/activity/helpers.py) | Added | [1-158](../../../tests/module/board/activity/activity/helpers.py#L1) | +158 | −0 |
| [`tests/module/board/activity/activity/test_degraded.py`](../../../tests/module/board/activity/activity/test_degraded.py) | Added | [1-86](../../../tests/module/board/activity/activity/test_degraded.py#L1) | +86 | −0 |
| [`tests/module/board/activity/activity/test_option.py`](../../../tests/module/board/activity/activity/test_option.py) | Added | [1-107](../../../tests/module/board/activity/activity/test_option.py#L1) | +107 | −0 |
| [`tests/module/board/activity/activity/test_team.py`](../../../tests/module/board/activity/activity/test_team.py) | Added | [1-123](../../../tests/module/board/activity/activity/test_team.py#L1) | +123 | −0 |
| [`tests/module/board/activity/approval/test_approval.py`](../../../tests/module/board/activity/approval/test_approval.py) | Added | [1-190](../../../tests/module/board/activity/approval/test_approval.py#L1) | +190 | −0 |
| [`tests/module/board/activity/screen/test_screen.py`](../../../tests/module/board/activity/screen/test_screen.py) | Added | [1-278](../../../tests/module/board/activity/screen/test_screen.py#L1) | +278 | −0 |
| [`tests/module/board/activity/start/stand_in_rule.py`](../../../tests/module/board/activity/start/stand_in_rule.py) | Added | [1-39](../../../tests/module/board/activity/start/stand_in_rule.py#L1) | +39 | −0 |
| [`tests/module/board/activity/start/test_start.py`](../../../tests/module/board/activity/start/test_start.py) | Added | [1-209](../../../tests/module/board/activity/start/test_start.py#L1) | +209 | −0 |
| [`tests/module/board/view/view/screen/test_screen.py`](../../../tests/module/board/view/view/screen/test_screen.py) | Added | [1-153](../../../tests/module/board/view/view/screen/test_screen.py#L1) | +153 | −0 |
| **58 files** | | | **+5083** | **−22** |
<!-- /changes -->

- [`src/hscaffold/command/board/show/show.py`](../../../src/hscaffold/command/board/show/show.py): the two new options, their help texts at [`src/hscaffold/command/board/show/show.py:38-41`](../../../src/hscaffold/command/board/show/show.py#L38-L41), and the call to the new flow.
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/core/terminal/README.md`](../../../src/hscaffold/core/terminal/README.md), [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) and [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md): the options and exit codes, the team screen, the five models and how the flow runs.
- [`src/hscaffold/core/terminal/output/view/activity/activity.py`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py): `ActivityScreenView`, with its package file [`src/hscaffold/core/terminal/output/view/activity/__init__.py`](../../../src/hscaffold/core/terminal/output/view/activity/__init__.py). The shared line printer is at [`src/hscaffold/core/terminal/output/view/activity/activity.py:102-120`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py#L102-L120).
- The five frozen models in [`src/hscaffold/model/module/board/activity/ticket/ticket.py`](../../../src/hscaffold/model/module/board/activity/ticket/ticket.py), [`src/hscaffold/model/module/board/activity/unknown/unknown.py`](../../../src/hscaffold/model/module/board/activity/unknown/unknown.py), [`src/hscaffold/model/module/board/activity/approval/approval.py`](../../../src/hscaffold/model/module/board/activity/approval/approval.py), [`src/hscaffold/model/module/board/activity/person/person.py`](../../../src/hscaffold/model/module/board/activity/person/person.py) and [`src/hscaffold/model/module/board/activity/screen/screen.py`](../../../src/hscaffold/model/module/board/activity/screen/screen.py), each with its grouped exceptions and package files. `claim_count` is at [`src/hscaffold/model/module/board/activity/screen/screen.py:356`](../../../src/hscaffold/model/module/board/activity/screen/screen.py#L356).
- [`src/hscaffold/module/board/activity/activity.py`](../../../src/hscaffold/module/board/activity/activity.py): the flow `TeamActivityView`.
- [`src/hscaffold/module/board/activity/screen/screen.py`](../../../src/hscaffold/module/board/activity/screen/screen.py), [`src/hscaffold/module/board/activity/approval/approval.py`](../../../src/hscaffold/module/board/activity/approval/approval.py) and [`src/hscaffold/module/board/activity/start/start.py`](../../../src/hscaffold/module/board/activity/start/start.py): the three read-only builders.
- [`src/hscaffold/module/board/view/view.py`](../../../src/hscaffold/module/board/view/view.py), lines [`228-297`](../../../src/hscaffold/module/board/view/view.py#L228-L297): `screen()` split out of `show()`.
- Tests of the command and view: [`tests/command/board/show/test_team.py`](../../../tests/command/board/show/test_team.py), [`tests/core/terminal/output/view/activity/activity/test_plain.py`](../../../tests/core/terminal/output/view/activity/activity/test_plain.py), [`tests/core/terminal/output/view/activity/activity/test_rich.py`](../../../tests/core/terminal/output/view/activity/activity/test_rich.py), [`tests/core/terminal/output/view/activity/activity/test_narrow.py`](../../../tests/core/terminal/output/view/activity/activity/test_narrow.py), [`tests/core/terminal/output/view/activity/activity/test_snapshot.py`](../../../tests/core/terminal/output/view/activity/activity/test_snapshot.py) and their sample in [`tests/core/terminal/output/view/activity/activity/helpers.py`](../../../tests/core/terminal/output/view/activity/activity/helpers.py).
- Model tests: [`tests/model/module/board/activity/ticket/test_ticket.py`](../../../tests/model/module/board/activity/ticket/test_ticket.py), [`tests/model/module/board/activity/unknown/test_unknown.py`](../../../tests/model/module/board/activity/unknown/test_unknown.py), [`tests/model/module/board/activity/approval/test_approval.py`](../../../tests/model/module/board/activity/approval/test_approval.py), [`tests/model/module/board/activity/person/test_person.py`](../../../tests/model/module/board/activity/person/test_person.py) and [`tests/model/module/board/activity/screen/test_screen.py`](../../../tests/model/module/board/activity/screen/test_screen.py).
- Flow and builder tests: [`tests/module/board/activity/activity/test_team.py`](../../../tests/module/board/activity/activity/test_team.py), [`tests/module/board/activity/activity/test_degraded.py`](../../../tests/module/board/activity/activity/test_degraded.py), [`tests/module/board/activity/activity/test_option.py`](../../../tests/module/board/activity/activity/test_option.py) with [`tests/module/board/activity/activity/helpers.py`](../../../tests/module/board/activity/activity/helpers.py) and [`tests/module/board/activity/activity/conftest.py`](../../../tests/module/board/activity/activity/conftest.py); [`tests/module/board/activity/screen/test_screen.py`](../../../tests/module/board/activity/screen/test_screen.py), [`tests/module/board/activity/approval/test_approval.py`](../../../tests/module/board/activity/approval/test_approval.py), [`tests/module/board/activity/start/test_start.py`](../../../tests/module/board/activity/start/test_start.py) with [`tests/module/board/activity/start/stand_in_rule.py`](../../../tests/module/board/activity/start/stand_in_rule.py); and [`tests/module/board/view/view/screen/test_screen.py`](../../../tests/module/board/view/view/screen/test_screen.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/board/activity -n 2
uv run pytest tests/model/module/board/activity -n 2
uv run pytest tests/core/terminal/output/view/activity -n 2
uv run pytest tests/command/board/show -n 2
uv run pytest tests/module/board/view -n 2
uv run pytest tests/convention -n 2
uv run hscaffold board --team --plain
```

## 🧾 Evidence

- [Tests](tests-evidences/pytest.txt): 38941 passed, 59 skipped, on the ticket's changes merged onto develop.
- [Type check](tests-evidences/mypy.txt): no issues in 6013 source files.
- [Ruff check](tests-evidences/ruff-check.txt): passed.
- [Ruff format](tests-evidences/ruff-format.txt): 54 files already formatted.
- [Merge onto develop](tests-evidences/onto-develop.txt): the checks ran on the changes merged onto develop at f6654f571d2f.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T5.26 and T6.13.
- [Ticket references](tests-evidences/ticket-refs.txt): the reference check of the ticket.
- [Plan view](tests-evidences/plan-view.txt): the plan check.
- [Verdict](tests-evidences/verdict.json): passed.

## 🧐 Assumptions accepted

- The folders are `module/board/activity/` and `core/terminal/output/view/activity/` instead of `work/in/progress/`: approved in the plan, matching the ticket graph area and the one-word folder rule.
- No `team.claim-idle-days` key exists: the idle time is `TicketClaim.IDLE_DAYS` (7 days), shown from half of it, with the exemptions of `IdleClaim` (in review, with a pull request).
- "No cache and no tool" includes a project with tool none: the team screen then fails with the error line of S-F9-01.
- An unknown assignee is a live claim whose person is no active member, shown as `unknown (<person id>)`, since the board cache holds no assignee.
- The claim command printed is `hscaffold claim take <ID>`, the real command of T6.09, not the mock-up's `hscaffold ticket claim`.
- `--person` implies `--team`, and an id that is no active person, an inactive one included, is refused with the usage exit code.
- With `--json` and no team section only the board JSON is printed, so the output stays valid JSON.
- `BoardView.show` with `--json` and no phase page now prints the empty board as JSON instead of text, which follows S-F6-01.
- Lines are not wrapped at 40 columns: accepted for this ticket, since acceptance criterion 7 is met and REQ-T09-05 is Proposed and a "should" outside F1.
- A missing or `None` required field raises its own `SE` exception through `validate_required`, and the cross-field validators are named `validate_*_unique`.
- Several live claims on one ticket (forbidden by BR-F9-01) keep the last one.
- A missing plan file is skipped silently, and an unreadable one with a warning.
- `idle_days=0` means never idle.
- Exit code 2 for an unknown person is the usage code, and the T6.12 roadmap row of the module board README now points to `module/board/activity/`.
- The test-side choices (sample data, role order, read-only checks by bytes and Git status, stand-in rule and tool) are within the briefs and accepted.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/core/terminal/output/view/activity/activity.py`](../../../src/hscaffold/core/terminal/output/view/activity/activity.py), [`tests/core/terminal/output/view/activity/activity/test_narrow.py`](../../../tests/core/terminal/output/view/activity/activity/test_narrow.py) | The view prints every line whole, so at 40 columns the person, claim, approval and unclaimed lines are wider than the terminal and words are cut. Wrap them under their own start, keep commands and paths whole on their own line (REQ-T09-05 AC6), and add a 40-column test that fails on a line wider than the width. The requirement is Proposed and a "should" outside F1, so this does not hold the merge. |
| [`src/hscaffold/module/board/activity/start/start.py`](../../../src/hscaffold/module/board/activity/start/start.py), [`src/hscaffold/module/board/view/advice/advice.py`](../../../src/hscaffold/module/board/view/advice/advice.py), [`src/hscaffold/module/board/view/view.py`](../../../src/hscaffold/module/board/view/view.py) | `UnclaimedTickets` copies the acceptance check and read-only rule build of `BoardAdvice`, and judges every Ready ticket a second time. Share the check, hand the done and record readers of `screen()` to `UnclaimedTickets`, and add a check of the time budget on the team path. |
| [`src/hscaffold/module/board/activity/activity.py`](../../../src/hscaffold/module/board/activity/activity.py), [`src/hscaffold/module/board/view/view.py`](../../../src/hscaffold/module/board/view/view.py) | `_claim_register` repeats `BoardView._claims`, so the claims file is read twice per run. Have `BoardView` take the injected `ClaimFile` and expose or return the register. |
| [`src/hscaffold/module/board/activity/start/start.py`](../../../src/hscaffold/module/board/activity/start/start.py) | Each ticket is judged alone, as `BoardAdvice` does. Confirm with the owner that an unclaimed Ready ticket whose areas overlap another person's running ticket is held. If it is not, pass the open tickets in. |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | T7.05 also holds this README and is still open: whichever of the two merges second must rebase it by hand. |
| [`docs/tickets/T6.12/TICKET.md`](TICKET.md) | "What it delivers" still names the `work/in/progress/` paths, which the approved plan moved to `activity/`. Make the two documents agree. |
| [`src/hscaffold/module/board/activity/approval/approval.py`](../../../src/hscaffold/module/board/activity/approval/approval.py) | The warning for an unreadable plan file gives only the exception type. Add the ticket id, which is not a secret. |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | In the diagram, the "no team section" edge leads to the `BoardView.entry` box, but the code calls `BoardView.show` and prints the no-team line. Give it its own node. |
