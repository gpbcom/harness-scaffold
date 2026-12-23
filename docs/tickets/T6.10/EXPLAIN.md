# 🎫 T6.10: Start rule across every person's tickets

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- With a team section in the configuration, the start rule refuses a ticket that overlaps another person's published ticket or open pull request, mergeable files left out, and names the person and ticket, or the pull request number, with the shared path.
- A prerequisite that another person holds and has not finished names that person.
- An allowed start publishes the ticket's areas and plan files as a comment on its board item. The start is refused if that cannot be written, or if the tool, the host, a record or the files of a pull request cannot be read.
- The project-management interface gains two optional operations to write and read comments, which GitHub Projects implements.
- The forced start exists as a method of the rule only: no command reaches it yet, and the note for a project without a tool is not printed yet (see Follow-ups).

## 🏗️ How it works

1. **Build the condition:** the rule builds a `StartTeam` only when the configuration has a team section or one is given, in [`src/hscaffold/module/ticket/start/rule/rule.py:97`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L97). Creating it calls nothing out.
2. **Read, once the plan is approved:** `judge` asks the condition to read and keeps its notes, in [`src/hscaffold/module/ticket/start/rule/rule.py:346`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L346). `read` first clears what the last read held, in [`src/hscaffold/module/ticket/start/rule/team/team.py:344`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L344).
3. **Read the board:** without a tool, only a note is kept, in [`src/hscaffold/module/ticket/start/rule/team/team.py:347`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L347). Otherwise the items are listed, and a tool that cannot be reached refuses at once, in [`src/hscaffold/module/ticket/start/rule/team/team.py:350-351`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L350-L351).
4. **Read the records of the others:** every item that has an assignee, is not the starter's and is neither closed nor Done is read, in [`src/hscaffold/module/ticket/start/rule/team/team.py:213-228`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L213-L228). The starter's tickets are those with the same assignee as this ticket's item, in [`src/hscaffold/module/ticket/start/rule/team/team.py:147-155`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L147-L155). Comments that cannot be read give a refusal reason.
5. **Take the last record:** the comments are scanned newest first for the ticket's marker as their first non-empty line, and the path lines are read, in [`src/hscaffold/module/ticket/start/rule/team/publication/publication.py:84-89`](../../../src/hscaffold/module/ticket/start/rule/team/publication/publication.py#L84-L89).
6. **Read the open pull requests:** the host lists them; an unreachable host refuses, and a host that degrades the list gives none, in [`src/hscaffold/module/ticket/start/rule/team/team.py:243-250`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L243-L250). A pull request whose branch ends in one of the starter's ticket IDs is skipped, in [`src/hscaffold/module/ticket/start/rule/team/team.py:254`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L254).
7. **Read their files with Git:** both branches are fetched into remote-tracking references, then diffed as `base...head`, in [`src/hscaffold/module/ticket/start/rule/team/change/change.py:85-92`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py#L85-L92). A Git that cannot start, times out or fails gives `None`, in [`src/hscaffold/module/ticket/start/rule/team/change/change.py:61-68`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py#L61-L68), which refuses the start.
8. **Hold the ticket:** a prerequisite another person holds is named, in [`src/hscaffold/module/ticket/start/rule/rule.py:156-161`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L156-L161). The plan files and areas of this ticket are compared with every holder, mergeable pairs left out, in [`src/hscaffold/module/ticket/start/rule/rule.py:355-357`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L355-L357).
9. **Publish an allowed start:** only when there is no reason at all, in [`src/hscaffold/module/ticket/start/rule/rule.py:363-366`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L363-L366). The record is written only if the paths differ from the last one, in [`src/hscaffold/module/ticket/start/rule/team/team.py:298-306`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L298-L306); without a tool nothing is published.
10. **Force (API only):** `force` logs each problem, comments on the items of the overlapped tickets, publishes, and still returns the assignee reasons and a failed publication, in [`src/hscaffold/module/ticket/start/rule/rule.py:298-309`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L298-L309).
11. **GitHub comments:** written with one REST `POST`, in [`src/hscaffold/extension/adapter/pm/github/github.py:1114-1115`](../../../src/hscaffold/extension/adapter/pm/github/github.py#L1114-L1115), and read 100 at a time until a short page, in [`src/hscaffold/extension/adapter/pm/github/github.py:1137-1144`](../../../src/hscaffold/extension/adapter/pm/github/github.py#L1137-L1144).

```mermaid
sequenceDiagram
    participant R as StartRule
    participant T as StartTeam
    participant B as Board
    participant H as Git host
    participant G as Own clone
    R->>T: read
    T->>B: list items, read comments
    T->>H: list open pull requests
    T->>G: fetch and diff
    T-->>R: holders and reasons
    R->>T: publish, when nothing holds
    T->>B: comment on own item
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/interfaces/pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md) | Modified | [42-64](../../../docs/technical/interfaces/pm-tool.md#L42), [124-127](../../../docs/technical/interfaces/pm-tool.md#L124) | +27 | −0 |
| [`src/hscaffold/extension/adapter/pm/README.md`](../../../src/hscaffold/extension/adapter/pm/README.md) | Modified | [168-177](../../../src/hscaffold/extension/adapter/pm/README.md#L168) | +10 | −0 |
| [`src/hscaffold/extension/adapter/pm/github/README.md`](../../../src/hscaffold/extension/adapter/pm/github/README.md) | Modified | [67-71](../../../src/hscaffold/extension/adapter/pm/github/README.md#L67) | +5 | −0 |
| [`src/hscaffold/extension/adapter/pm/github/github.py`](../../../src/hscaffold/extension/adapter/pm/github/github.py) | Modified | [50](../../../src/hscaffold/extension/adapter/pm/github/github.py#L50), [88](../../../src/hscaffold/extension/adapter/pm/github/github.py#L88), [1097-1145](../../../src/hscaffold/extension/adapter/pm/github/github.py#L1097) | +51 | −0 |
| [`src/hscaffold/extension/adapter/pm/tool.py`](../../../src/hscaffold/extension/adapter/pm/tool.py) | Modified | [274-310](../../../src/hscaffold/extension/adapter/pm/tool.py#L274) | +37 | −0 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [30-31](../../../src/hscaffold/module/ticket/README.md#L30), [677-680](../../../src/hscaffold/module/ticket/README.md#L677), [693-773](../../../src/hscaffold/module/ticket/README.md#L693), [1079-1083](../../../src/hscaffold/module/ticket/README.md#L1079) | +92 | −2 |
| [`src/hscaffold/module/ticket/start/rule/rule.py`](../../../src/hscaffold/module/ticket/start/rule/rule.py) | Modified | [23](../../../src/hscaffold/module/ticket/start/rule/rule.py#L23), [27](../../../src/hscaffold/module/ticket/start/rule/rule.py#L27), [44-45](../../../src/hscaffold/module/ticket/start/rule/rule.py#L44), [47-51](../../../src/hscaffold/module/ticket/start/rule/rule.py#L47), [73](../../../src/hscaffold/module/ticket/start/rule/rule.py#L73), [86-87](../../../src/hscaffold/module/ticket/start/rule/rule.py#L86), [97-98](../../../src/hscaffold/module/ticket/start/rule/rule.py#L97), [125-162](../../../src/hscaffold/module/ticket/start/rule/rule.py#L125), [284-310](../../../src/hscaffold/module/ticket/start/rule/rule.py#L284), [321-323](../../../src/hscaffold/module/ticket/start/rule/rule.py#L321), [325](../../../src/hscaffold/module/ticket/start/rule/rule.py#L325), [345-349](../../../src/hscaffold/module/ticket/start/rule/rule.py#L345), [355-357](../../../src/hscaffold/module/ticket/start/rule/rule.py#L355), [363-366](../../../src/hscaffold/module/ticket/start/rule/rule.py#L363) | +95 | −4 |
| [`src/hscaffold/module/ticket/start/rule/team/__init__.py`](../../../src/hscaffold/module/ticket/start/rule/team/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/start/rule/team/change/__init__.py`](../../../src/hscaffold/module/ticket/start/rule/team/change/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/start/rule/team/change/change.py`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py) | Added | [1-98](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py#L1) | +98 | −0 |
| [`src/hscaffold/module/ticket/start/rule/team/publication/__init__.py`](../../../src/hscaffold/module/ticket/start/rule/team/publication/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/start/rule/team/publication/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/start/rule/team/publication/publication.py`](../../../src/hscaffold/module/ticket/start/rule/team/publication/publication.py) | Added | [1-91](../../../src/hscaffold/module/ticket/start/rule/team/publication/publication.py#L1) | +91 | −0 |
| [`src/hscaffold/module/ticket/start/rule/team/team.py`](../../../src/hscaffold/module/ticket/start/rule/team/team.py) | Added | [1-359](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L1) | +359 | −0 |
| [`tests/contract/pm/github/comment/test_comment.py`](../../../tests/contract/pm/github/comment/test_comment.py) | Added | [1-150](../../../tests/contract/pm/github/comment/test_comment.py#L1) | +150 | −0 |
| [`tests/contract/pm/github/recording/api.py`](../../../tests/contract/pm/github/recording/api.py) | Modified | [40](../../../tests/contract/pm/github/recording/api.py#L40), [75-80](../../../tests/contract/pm/github/recording/api.py#L75), [85](../../../tests/contract/pm/github/recording/api.py#L85), [96](../../../tests/contract/pm/github/recording/api.py#L96), [136-137](../../../tests/contract/pm/github/recording/api.py#L136), [158-163](../../../tests/contract/pm/github/recording/api.py#L158) | +17 | −3 |
| [`tests/contract/pm/github/recording/board.py`](../../../tests/contract/pm/github/recording/board.py) | Modified | [39](../../../tests/contract/pm/github/recording/board.py#L39), [181](../../../tests/contract/pm/github/recording/board.py#L181), [374-400](../../../tests/contract/pm/github/recording/board.py#L374), [408-410](../../../tests/contract/pm/github/recording/board.py#L408), [461-466](../../../tests/contract/pm/github/recording/board.py#L461) | +38 | −0 |
| [`tests/extension/adapter/pm/test_comment.py`](../../../tests/extension/adapter/pm/test_comment.py) | Added | [1-55](../../../tests/extension/adapter/pm/test_comment.py#L1) | +55 | −0 |
| [`tests/module/ticket/start/rule/rule/team/conftest.py`](../../../tests/module/ticket/start/rule/rule/team/conftest.py) | Added | [1-16](../../../tests/module/ticket/start/rule/rule/team/conftest.py#L1) | +16 | −0 |
| [`tests/module/ticket/start/rule/rule/team/helpers.py`](../../../tests/module/ticket/start/rule/rule/team/helpers.py) | Added | [1-145](../../../tests/module/ticket/start/rule/rule/team/helpers.py#L1) | +145 | −0 |
| [`tests/module/ticket/start/rule/rule/team/lock/test_plain.py`](../../../tests/module/ticket/start/rule/rule/team/lock/test_plain.py) | Added | [1-31](../../../tests/module/ticket/start/rule/rule/team/lock/test_plain.py#L1) | +31 | −0 |
| [`tests/module/ticket/start/rule/rule/team/lock/test_pull.py`](../../../tests/module/ticket/start/rule/rule/team/lock/test_pull.py) | Added | [1-37](../../../tests/module/ticket/start/rule/rule/team/lock/test_pull.py#L1) | +37 | −0 |
| [`tests/module/ticket/start/rule/rule/team/lock/test_ticket.py`](../../../tests/module/ticket/start/rule/rule/team/lock/test_ticket.py) | Added | [1-96](../../../tests/module/ticket/start/rule/rule/team/lock/test_ticket.py#L1) | +96 | −0 |
| [`tests/module/ticket/start/rule/rule/team/refusal/test_publish.py`](../../../tests/module/ticket/start/rule/rule/team/refusal/test_publish.py) | Added | [1-32](../../../tests/module/ticket/start/rule/rule/team/refusal/test_publish.py#L1) | +32 | −0 |
| [`tests/module/ticket/start/rule/rule/team/refusal/test_unreachable.py`](../../../tests/module/ticket/start/rule/rule/team/refusal/test_unreachable.py) | Added | [1-25](../../../tests/module/ticket/start/rule/rule/team/refusal/test_unreachable.py#L1) | +25 | −0 |
| [`tests/module/ticket/start/rule/rule/team/test_force.py`](../../../tests/module/ticket/start/rule/rule/team/test_force.py) | Added | [1-70](../../../tests/module/ticket/start/rule/rule/team/test_force.py#L1) | +70 | −0 |
| [`tests/module/ticket/start/rule/rule/team/test_prerequisite.py`](../../../tests/module/ticket/start/rule/rule/team/test_prerequisite.py) | Added | [1-22](../../../tests/module/ticket/start/rule/rule/team/test_prerequisite.py#L1) | +22 | −0 |
| [`tests/module/ticket/start/rule/team/change/test_change.py`](../../../tests/module/ticket/start/rule/team/change/test_change.py) | Added | [1-136](../../../tests/module/ticket/start/rule/team/change/test_change.py#L1) | +136 | −0 |
| [`tests/module/ticket/start/rule/team/publication/test_publication.py`](../../../tests/module/ticket/start/rule/team/publication/test_publication.py) | Added | [1-94](../../../tests/module/ticket/start/rule/team/publication/test_publication.py#L1) | +94 | −0 |
| [`tests/module/ticket/start/rule/team/stand_in_host.py`](../../../tests/module/ticket/start/rule/team/stand_in_host.py) | Added | [1-57](../../../tests/module/ticket/start/rule/team/stand_in_host.py#L1) | +57 | −0 |
| [`tests/module/ticket/start/rule/team/stand_in_tool.py`](../../../tests/module/ticket/start/rule/team/stand_in_tool.py) | Added | [1-103](../../../tests/module/ticket/start/rule/team/stand_in_tool.py#L1) | +103 | −0 |
| [`tests/module/ticket/start/rule/team/team/helpers.py`](../../../tests/module/ticket/start/rule/team/team/helpers.py) | Added | [1-122](../../../tests/module/ticket/start/rule/team/team/helpers.py#L1) | +122 | −0 |
| [`tests/module/ticket/start/rule/team/team/test_forced.py`](../../../tests/module/ticket/start/rule/team/team/test_forced.py) | Added | [1-85](../../../tests/module/ticket/start/rule/team/team/test_forced.py#L1) | +85 | −0 |
| [`tests/module/ticket/start/rule/team/team/test_publish.py`](../../../tests/module/ticket/start/rule/team/team/test_publish.py) | Added | [1-98](../../../tests/module/ticket/start/rule/team/team/test_publish.py#L1) | +98 | −0 |
| [`tests/module/ticket/start/rule/team/team/test_read.py`](../../../tests/module/ticket/start/rule/team/team/test_read.py) | Added | [1-220](../../../tests/module/ticket/start/rule/team/team/test_read.py#L1) | +220 | −0 |
| **34 files** | | | **+2515** | **−9** |
<!-- /changes -->

- [`docs/technical/interfaces/pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md), lines [`42-64`](../../../docs/technical/interfaces/pm-tool.md#L42-L64) and [`124-127`](../../../docs/technical/interfaces/pm-tool.md#L124-L127): the two comment operations, their default degradation and what the start rule does with them.
- [`src/hscaffold/extension/adapter/pm/tool.py`](../../../src/hscaffold/extension/adapter/pm/tool.py), lines [`274-310`](../../../src/hscaffold/extension/adapter/pm/tool.py#L274-L310): `comment` and `comments`, concrete and degrading by default. The README of the folder says the same at [`src/hscaffold/extension/adapter/pm/README.md:168-177`](../../../src/hscaffold/extension/adapter/pm/README.md#L168-L177).
- [`src/hscaffold/extension/adapter/pm/github/github.py`](../../../src/hscaffold/extension/adapter/pm/github/github.py), lines [`1097-1145`](../../../src/hscaffold/extension/adapter/pm/github/github.py#L1097-L1145): the GitHub overrides, with the page size at [`src/hscaffold/extension/adapter/pm/github/github.py:88`](../../../src/hscaffold/extension/adapter/pm/github/github.py#L88). Described in [`src/hscaffold/extension/adapter/pm/github/README.md:67-71`](../../../src/hscaffold/extension/adapter/pm/github/README.md#L67-L71).
- [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), lines [`693-773`](../../../src/hscaffold/module/ticket/README.md#L693-L773): a section on the start rule across the team, with its flowchart, plus the judging list at [`src/hscaffold/module/ticket/README.md:677-680`](../../../src/hscaffold/module/ticket/README.md#L677-L680) and the structure tree at [`src/hscaffold/module/ticket/README.md:1079-1083`](../../../src/hscaffold/module/ticket/README.md#L1079-L1083).
- [`src/hscaffold/module/ticket/start/rule/rule.py`](../../../src/hscaffold/module/ticket/start/rule/rule.py): areas and paths of a ticket at [`src/hscaffold/module/ticket/start/rule/rule.py:125-161`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L125-L161), `force` at [`src/hscaffold/module/ticket/start/rule/rule.py:284-309`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L284-L309) and the team condition in `judge` at [`src/hscaffold/module/ticket/start/rule/rule.py:345-366`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L345-L366).
- [`src/hscaffold/module/ticket/start/rule/team/team.py`](../../../src/hscaffold/module/ticket/start/rule/team/team.py), lines [`25-359`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L25-L359): `StartTeam`, which reads, publishes and tells.
- [`src/hscaffold/module/ticket/start/rule/team/change/change.py`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py), lines [`14-98`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py#L14-L98): `PullRequestChanges`.
- [`src/hscaffold/module/ticket/start/rule/team/publication/publication.py`](../../../src/hscaffold/module/ticket/start/rule/team/publication/publication.py), lines [`8-91`](../../../src/hscaffold/module/ticket/start/rule/team/publication/publication.py#L8-L91): `StartPublication`, the format of a record.
- Acceptance tests of the rule with two clones: [`tests/module/ticket/start/rule/rule/team/`](../../../tests/module/ticket/start/rule/rule/team/), with the fixtures in [`tests/module/ticket/start/rule/rule/team/helpers.py`](../../../tests/module/ticket/start/rule/rule/team/helpers.py).
- Unit tests of the three classes: [`tests/module/ticket/start/rule/team/`](../../../tests/module/ticket/start/rule/team/), with the stand-in host and tool.
- Interface and adapter tests: [`tests/extension/adapter/pm/test_comment.py`](../../../tests/extension/adapter/pm/test_comment.py) and [`tests/contract/pm/github/comment/test_comment.py`](../../../tests/contract/pm/github/comment/test_comment.py). The recorded GitHub API learns comments and a delayed failure in [`tests/contract/pm/github/recording/board.py:374-400`](../../../tests/contract/pm/github/recording/board.py#L374-L400) and [`tests/contract/pm/github/recording/api.py:75-80`](../../../tests/contract/pm/github/recording/api.py#L75-L80).

## 🧪 How to test it

```bash
uv run pytest tests/module/ticket/start/rule -n 2
uv run pytest tests/extension/adapter/pm tests/contract/pm/github -n 2
uv run pytest tests/convention -n 2
uv run mypy src tests --exclude '^tests/(harness|ci)/'
```

The first runs the team condition against real Git clones, the second the comment operations against the recorded GitHub API, the third the repository conventions and the last the types.

## 🧾 Evidence

The checks ran on this ticket's changes merged onto `origin/develop` 5b9b6989fee7 ([verdict](tests-evidences/verdict.json), [merge](tests-evidences/onto-develop.txt)).

- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): passed, 30 files already formatted.
- [mypy](tests-evidences/mypy.txt): passed, no issues in 5457 source files.
- [pytest](tests-evidences/pytest.txt): 35437 passed, 58 skipped, 1 warning.
- [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): passed, no folder over the limit.
- [ticket refs](tests-evidences/ticket-refs.txt): passed.
- [plan view](tests-evidences/plan-view.txt): passed.
- [review findings](tests-evidences/review-findings.json) and [planner facts](tests-evidences/planner-facts.md): the working records of the review and the plan.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/group/run/run.py`](../../../src/hscaffold/module/ticket/group/run/run.py), [`src/hscaffold/command/ticket`](../../../src/hscaffold/command/ticket/), [`tests/module/ticket/group/run`](../../../tests/module/ticket/group/run/) | The ticket assumes P5 already wired `--force`, but no `--force` option exists and nothing calls `StartRule.force`. `StartRule.notes` (NOT_VISIBLE_NOTE) is never printed either. AC9 and AC10 hold at the rule's API only, so the person cannot reach them yet. File a ticket that adds `--force` to `ticket run` and `ticket next`, has GroupRun call `rule.force` on a held ticket, and prints `rule.notes` as a line. Each needs an end-to-end test. |
| [`src/hscaffold/module/ticket/start/rule/team/team.py`](../../../src/hscaffold/module/ticket/start/rule/team/team.py), [`src/hscaffold/extension/adapter/pm/github/github.py`](../../../src/hscaffold/extension/adapter/pm/github/github.py) | Each start makes two GitHub calls for every open item of another person (`_node`, then the comment pages), plus three or four more to publish. GroupRun._pass then repeats this on every pass for every held ticket. Consider a cache of the read for one pass (or the 30 s cache of UC-F9-04), or reading the comments in the same GraphQL query as list_items. |
| [`src/hscaffold/module/ticket/start/rule/team/change/change.py`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py), [`tests/module/ticket/start/rule/team/change/test_change.py`](../../../tests/module/ticket/start/rule/team/change/test_change.py) | A pull request whose head lives only in a fork cannot be fetched from `origin`. It gives None, and UNREAD_PULL_REASON then refuses every start of the whole team while that pull request is open. A fork head that shares its name with a branch of `origin` reads the wrong branch. Fetch the host's pull request reference instead (`refs/pull/<n>/head` on GitHub), or have the host adapter give the head's repository. |
| [`src/hscaffold/module/ticket/start/rule/team/change/change.py`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py) | GIT_TIMEOUT_S is 120 s, and the pull requests are fetched one after the other, so a slow remote can hold one judgement for minutes. Consider one fetch for every head, or a shorter limit. |
| [`src/hscaffold/module/ticket/start/rule/team/team.py`](../../../src/hscaffold/module/ticket/start/rule/team/team.py), [`src/hscaffold/module/ticket/start/rule/rule.py`](../../../src/hscaffold/module/ticket/start/rule/rule.py) | The record of a Done or closed item is ignored, but nothing tells the person, whereas 5a says the line says so. Add a note naming the stale records that were ignored. |
| [`src/hscaffold/module/ticket/group/run/run.py`](../../../src/hscaffold/module/ticket/group/run/run.py) | `_held_single` lets a ticket run when it is held only by its own reasons (LIMIT_REASON, STARTED_REASON). `judge` publishes only on a verdict with no reasons, so a single ticket that the machine limit held when it was judged starts without its record on the board. Publish before the run starts on that path too. |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | The Mermaid flowchart of 'The start rule across the team' shows an unreadable record refusing at once. The code collects that reason and still reads the pull requests (`read` returns every reason, the tool's before the host's). Change the edge so it shows the reasons being collected. |
