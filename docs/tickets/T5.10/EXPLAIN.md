# 🎫 T5.10: Finish: one commit and its pull request

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- After a person approves the push, running the ticket again makes one commit that holds only the ticket's changed files, on the ticket's work branch and on top of the development branch.
- It pushes that branch through the Git host adapter, finds or opens the pull request, labels it and turns automerge on where the host can.
- On a plain Git host it pushes the branch and says that no pull request was opened.
- A failed push or pull request keeps the commit, so the next run publishes it without making a second one.
- Nothing here merges a pull request, and the main checkout's HEAD, index and files are not touched by the commit.

## 🏗️ How it works

1. **The call.** `hscaffold ticket run <ID>` goes through `TicketGroupRun`. For one ticket it runs the tasks, then hands the ended run to `_close_out`, in [`src/hscaffold/module/ticket/group/run/run.py:388`](../../../src/hscaffold/module/ticket/group/run/run.py#L388). Group members pass through the same helper in [`src/hscaffold/module/ticket/group/run/run.py:304`](../../../src/hscaffold/module/ticket/group/run/run.py#L304).
2. **An approved ticket is not left out.** The start rule counts an approved ticket as done. One that is complete and not merged still runs, so that it can be finished, in [`src/hscaffold/module/ticket/group/run/run.py:217`](../../../src/hscaffold/module/ticket/group/run/run.py#L217) and [`src/hscaffold/module/ticket/group/run/run.py:267`](../../../src/hscaffold/module/ticket/group/run/run.py#L267).
3. **Only an approved, successful run is finished.** `_close_out` returns the run's exit code unless the push is approved and the run succeeded. Otherwise it builds a `TicketFinish` with its factory and executes it, in [`src/hscaffold/module/ticket/group/run/run.py:245-253`](../../../src/hscaffold/module/ticket/group/run/run.py#L245-L253).
4. **The gate and the set-up.** `initialize` passes the push gate again, resolves the adapter as an agent, loads the mergeable files and the ticket's own files, and refuses a long-lived work branch, in [`src/hscaffold/module/ticket/finish/finish.py:214-239`](../../../src/hscaffold/module/ticket/finish/finish.py#L214-L239). Nothing is committed before it returns.
5. **The base and an earlier commit.** The development branch is fetched when there is an `origin`, and the commit already at the tip of the work branch is looked for, in [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:337`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L337) and [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:354`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L354).
6. **The selection.** With no earlier commit, the changed files are read from `git status`, split into own and foreign, and each foreign one is named, in [`src/hscaffold/module/ticket/finish/finish.py:168-173`](../../../src/hscaffold/module/ticket/finish/finish.py#L168-L173).
7. **The rebuild.** A detached worktree is added beside the checkout. Each own file is copied, merged or left to its command, the commands run, the commit is made and the work branch is moved to it, in [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py:405-422`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L405-L422).
8. **The push.** The branch is pushed through the adapter, with one retry after a fetch, in [`src/hscaffold/module/ticket/finish/publish/publish.py:153`](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L153).
9. **The pull request.** An existing one is returned. Otherwise it is opened, labelled and set to automerge, in [`src/hscaffold/module/ticket/finish/publish/publish.py:184`](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L184).
10. **The record and the clean-up.** The commit and the pull request are printed and added to [`PROGRESS.md`](PROGRESS.md) once each, in [`src/hscaffold/module/ticket/finish/finish.py:139`](../../../src/hscaffold/module/ticket/finish/finish.py#L139), and `close` removes any temporary worktree left, in [`src/hscaffold/module/ticket/finish/finish.py:287`](../../../src/hscaffold/module/ticket/finish/finish.py#L287).

```mermaid
sequenceDiagram
    participant G as TicketGroupRun
    participant F as TicketFinish
    participant R as FinishRebuild
    participant P as FinishPublish
    participant H as Git host adapter
    G->>F: execute, only when approved and successful
    F->>F: initialize, gate and own files
    F->>R: base, existing, build
    R-->>F: commit sha
    F->>P: push
    P->>H: push_branch, once more after a fetch
    F->>P: open_pull_request
    P->>H: find, open, label, enable automerge
    F->>R: remove, on close
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [24-27](../../../src/hscaffold/module/ticket/README.md#L24), [664-716](../../../src/hscaffold/module/ticket/README.md#L664), [838-844](../../../src/hscaffold/module/ticket/README.md#L838), [904](../../../src/hscaffold/module/ticket/README.md#L904), [907-908](../../../src/hscaffold/module/ticket/README.md#L907) | +67 | −3 |
| [`src/hscaffold/module/ticket/finish/__init__.py`](../../../src/hscaffold/module/ticket/finish/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/finish/exception/__init__.py`](../../../src/hscaffold/module/ticket/finish/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/module/ticket/finish/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py) | Added | [1-78](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/module/ticket/finish/factory/__init__.py`](../../../src/hscaffold/module/ticket/finish/factory/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/finish/factory/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/finish/factory/factory.py`](../../../src/hscaffold/module/ticket/finish/factory/factory.py) | Added | [1-61](../../../src/hscaffold/module/ticket/finish/factory/factory.py#L1) | +61 | −0 |
| [`src/hscaffold/module/ticket/finish/finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py) | Added | [1-305](../../../src/hscaffold/module/ticket/finish/finish.py#L1) | +305 | −0 |
| [`src/hscaffold/module/ticket/finish/publish/__init__.py`](../../../src/hscaffold/module/ticket/finish/publish/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/finish/publish/publish.py`](../../../src/hscaffold/module/ticket/finish/publish/publish.py) | Added | [1-219](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L1) | +219 | −0 |
| [`src/hscaffold/module/ticket/finish/rebuild/__init__.py`](../../../src/hscaffold/module/ticket/finish/rebuild/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/finish/rebuild/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py) | Added | [1-439](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L1) | +439 | −0 |
| [`src/hscaffold/module/ticket/finish/selection/__init__.py`](../../../src/hscaffold/module/ticket/finish/selection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/finish/selection/selection.py`](../../../src/hscaffold/module/ticket/finish/selection/selection.py) | Added | [1-80](../../../src/hscaffold/module/ticket/finish/selection/selection.py#L1) | +80 | −0 |
| [`src/hscaffold/module/ticket/group/run/run.py`](../../../src/hscaffold/module/ticket/group/run/run.py) | Modified | [18](../../../src/hscaffold/module/ticket/group/run/run.py#L18), [23](../../../src/hscaffold/module/ticket/group/run/run.py#L23), [47-48](../../../src/hscaffold/module/ticket/group/run/run.py#L47), [67-71](../../../src/hscaffold/module/ticket/group/run/run.py#L67), [89](../../../src/hscaffold/module/ticket/group/run/run.py#L89), [102](../../../src/hscaffold/module/ticket/group/run/run.py#L102), [113-114](../../../src/hscaffold/module/ticket/group/run/run.py#L113), [217-254](../../../src/hscaffold/module/ticket/group/run/run.py#L217), [264](../../../src/hscaffold/module/ticket/group/run/run.py#L264), [267](../../../src/hscaffold/module/ticket/group/run/run.py#L267), [304](../../../src/hscaffold/module/ticket/group/run/run.py#L304), [388](../../../src/hscaffold/module/ticket/group/run/run.py#L388), [removed after 389](../../../src/hscaffold/module/ticket/group/run/run.py#L389) | +55 | −3 |
| [`tests/module/ticket/finish/exception/test_ticket_finish_errors.py`](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py) | Added | [1-61](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py#L1) | +61 | −0 |
| [`tests/module/ticket/finish/factory/test_factory.py`](../../../tests/module/ticket/finish/factory/test_factory.py) | Added | [1-23](../../../tests/module/ticket/finish/factory/test_factory.py#L1) | +23 | −0 |
| [`tests/module/ticket/finish/finish/helpers.py`](../../../tests/module/ticket/finish/finish/helpers.py) | Added | [1-121](../../../tests/module/ticket/finish/finish/helpers.py#L1) | +121 | −0 |
| [`tests/module/ticket/finish/finish/test_commit.py`](../../../tests/module/ticket/finish/finish/test_commit.py) | Added | [1-104](../../../tests/module/ticket/finish/finish/test_commit.py#L1) | +104 | −0 |
| [`tests/module/ticket/finish/finish/test_plain.py`](../../../tests/module/ticket/finish/finish/test_plain.py) | Added | [1-24](../../../tests/module/ticket/finish/finish/test_plain.py#L1) | +24 | −0 |
| [`tests/module/ticket/finish/finish/test_refusal.py`](../../../tests/module/ticket/finish/finish/test_refusal.py) | Added | [1-59](../../../tests/module/ticket/finish/finish/test_refusal.py#L1) | +59 | −0 |
| [`tests/module/ticket/finish/finish/test_repeat.py`](../../../tests/module/ticket/finish/finish/test_repeat.py) | Added | [1-38](../../../tests/module/ticket/finish/finish/test_repeat.py#L1) | +38 | −0 |
| [`tests/module/ticket/finish/publish/test_publish.py`](../../../tests/module/ticket/finish/publish/test_publish.py) | Added | [1-226](../../../tests/module/ticket/finish/publish/test_publish.py#L1) | +226 | −0 |
| [`tests/module/ticket/finish/rebuild/stand_in_mergeable.py`](../../../tests/module/ticket/finish/rebuild/stand_in_mergeable.py) | Added | [1-17](../../../tests/module/ticket/finish/rebuild/stand_in_mergeable.py#L1) | +17 | −0 |
| [`tests/module/ticket/finish/rebuild/test_rebuild.py`](../../../tests/module/ticket/finish/rebuild/test_rebuild.py) | Added | [1-229](../../../tests/module/ticket/finish/rebuild/test_rebuild.py#L1) | +229 | −0 |
| [`tests/module/ticket/finish/selection/test_selection.py`](../../../tests/module/ticket/finish/selection/test_selection.py) | Added | [1-85](../../../tests/module/ticket/finish/selection/test_selection.py#L1) | +85 | −0 |
| [`tests/module/ticket/finish/stand_in_host.py`](../../../tests/module/ticket/finish/stand_in_host.py) | Added | [1-85](../../../tests/module/ticket/finish/stand_in_host.py#L1) | +85 | −0 |
| [`tests/module/ticket/group/run/test_run.py`](../../../tests/module/ticket/group/run/test_run.py) | Modified | [5](../../../tests/module/ticket/group/run/test_run.py#L5), [19-20](../../../tests/module/ticket/group/run/test_run.py#L19), [23](../../../tests/module/ticket/group/run/test_run.py#L23), [190-233](../../../tests/module/ticket/group/run/test_run.py#L190) | +48 | −1 |
| **27 files** | | | **+2447** | **−7** |
<!-- /changes -->

- [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md): a new "Finishing a ticket" section with its flowchart, lines [`582-634`](../../../src/hscaffold/module/ticket/README.md#L582-L634), and the new folder in the structure, lines [`751-757`](../../../src/hscaffold/module/ticket/README.md#L751-L757).
- [`src/hscaffold/module/ticket/finish/finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py): `TicketFinish`, the step that ties the parts together, lines [`34-305`](../../../src/hscaffold/module/ticket/finish/finish.py#L34-L305).
- [`src/hscaffold/module/ticket/finish/rebuild/rebuild.py`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py): `FinishRebuild`, the one commit built in a temporary worktree. See the conflict rules at lines [`228-269`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L228-L269) and `build` at lines [`382-424`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py#L382-L424).
- [`src/hscaffold/module/ticket/finish/publish/publish.py`](../../../src/hscaffold/module/ticket/finish/publish/publish.py): `FinishPublish`, the push with its single retry and the pull request, lines [`153-219`](../../../src/hscaffold/module/ticket/finish/publish/publish.py#L153-L219).
- [`src/hscaffold/module/ticket/finish/selection/selection.py`](../../../src/hscaffold/module/ticket/finish/selection/selection.py): `FinishSelection`, which lists the changed paths and separates the ticket's own, lines [`37-80`](../../../src/hscaffold/module/ticket/finish/selection/selection.py#L37-L80).
- [`src/hscaffold/module/ticket/finish/factory/factory.py`](../../../src/hscaffold/module/ticket/finish/factory/factory.py): `TicketFinishFactory`, since a runnable is built only in a factory, lines [`15-61`](../../../src/hscaffold/module/ticket/finish/factory/factory.py#L15-L61).
- [`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py): the error family, seven classes, lines [`11-78`](../../../src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py#L11-L78), re-exported by [`src/hscaffold/module/ticket/finish/exception/__init__.py`](../../../src/hscaffold/module/ticket/finish/exception/__init__.py).
- The package files [`src/hscaffold/module/ticket/finish/__init__.py`](../../../src/hscaffold/module/ticket/finish/__init__.py), [`src/hscaffold/module/ticket/finish/factory/__init__.py`](../../../src/hscaffold/module/ticket/finish/factory/__init__.py), [`src/hscaffold/module/ticket/finish/publish/__init__.py`](../../../src/hscaffold/module/ticket/finish/publish/__init__.py), [`src/hscaffold/module/ticket/finish/rebuild/__init__.py`](../../../src/hscaffold/module/ticket/finish/rebuild/__init__.py) and [`src/hscaffold/module/ticket/finish/selection/__init__.py`](../../../src/hscaffold/module/ticket/finish/selection/__init__.py) make the new folders importable.
- [`src/hscaffold/module/ticket/group/run/run.py`](../../../src/hscaffold/module/ticket/group/run/run.py): the finish is wired into the ticket run, lines [`217-253`](../../../src/hscaffold/module/ticket/group/run/run.py#L217-L253), with the gate for a done ticket at line [`267`](../../../src/hscaffold/module/ticket/group/run/run.py#L267).
- Tests of the parts: [`tests/module/ticket/finish/exception/test_ticket_finish_errors.py`](../../../tests/module/ticket/finish/exception/test_ticket_finish_errors.py), [`tests/module/ticket/finish/factory/test_factory.py`](../../../tests/module/ticket/finish/factory/test_factory.py), [`tests/module/ticket/finish/selection/test_selection.py`](../../../tests/module/ticket/finish/selection/test_selection.py), [`tests/module/ticket/finish/rebuild/test_rebuild.py`](../../../tests/module/ticket/finish/rebuild/test_rebuild.py) with [`tests/module/ticket/finish/rebuild/stand_in_mergeable.py`](../../../tests/module/ticket/finish/rebuild/stand_in_mergeable.py), and [`tests/module/ticket/finish/publish/test_publish.py`](../../../tests/module/ticket/finish/publish/test_publish.py).
- Tests of the whole step: [`tests/module/ticket/finish/finish/test_commit.py`](../../../tests/module/ticket/finish/finish/test_commit.py), [`tests/module/ticket/finish/finish/test_plain.py`](../../../tests/module/ticket/finish/finish/test_plain.py), [`tests/module/ticket/finish/finish/test_refusal.py`](../../../tests/module/ticket/finish/finish/test_refusal.py) and [`tests/module/ticket/finish/finish/test_repeat.py`](../../../tests/module/ticket/finish/finish/test_repeat.py), with [`tests/module/ticket/finish/finish/helpers.py`](../../../tests/module/ticket/finish/finish/helpers.py).
- [`tests/module/ticket/finish/stand_in_host.py`](../../../tests/module/ticket/finish/stand_in_host.py): a host with pull requests that records its calls and pushes for real through Git.
- [`tests/module/ticket/group/run/test_run.py`](../../../tests/module/ticket/group/run/test_run.py): a run awaiting the review finishes nothing, and a run after the approval makes one commit and one pull request.

## 🧪 How to test it

```bash
uv run pytest tests/module/ticket/finish -n 2
uv run pytest tests/module/ticket/group/run -n 2
uv run pytest tests/convention -n 2
```

The first runs the finish's own tests, against real Git repositories and the stand-in host. The second checks the wiring into the ticket run. The third checks the rules of [`AGENT.md`](../../../AGENT.md) on the new package.

## 🧾 Evidence

All checks ran on the ticket's own changes merged onto `origin/develop`.

- [Verdict](tests-evidences/verdict.json): passed.
- [Onto develop](tests-evidences/onto-develop.txt): passed.
- [Ruff check](tests-evidences/ruff-check.txt): passed.
- [Ruff format](tests-evidences/ruff-format.txt): passed, 26 files already formatted.
- [Mypy](tests-evidences/mypy.txt): passed, no issues found.
- [Pytest](tests-evidences/pytest.txt): 31036 passed, 58 skipped.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): passed.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.

## 🧐 Assumptions accepted

- [`TICKET.md`](TICKET.md): the pull request is opened through the adapter interface as it stands, and no board card is moved (the card belongs to T4/P6).
- [`TICKET.md`](TICKET.md): `git.automerge-label`, the existing `GitConfig` key, stands in for the Proposed `git.pull-request.labels`, and the rebuild on `origin/develop` with regenerated files follows UC-F5-08.
- [`TICKET.md`](TICKET.md): a conflict that no mergeable rule resolves stops the finish with `SETicketFinishConflict` instead of calling the integrator agent (the most conservative option).
- K04: `StandInHost` records every push attempt and has settable answer attributes. It is a test-only stand-in that pushes for real through `PlainGitAdapter`, so it is no mock.
- K04/K10: finish errors chain the host error as their cause and quote only the branch and the error's class name, never its text, so no URL or token is repeated (tested with a token in the push address).
- K04/K10: a `Degradation` from `push_branch` raises `SETicketFinishPushFailed` without a retry. Unauthorised, rate-limited and not-found errors are not retried. A failed fetch before the second push is only a warning. This matches "retried once after a fetch, never in a loop".
- K08: a copy record lists only its new path. An untracked nested repository is listed with its trailing slash.
- K09: a generated entry with no command, a command that cannot start, and files that all equal the base are refusals, so the ticket's change is never dropped silently.
- K09: a list file deleted in the checkout is removed only when `develop` did not change it since the merge-base. Otherwise it is a conflict.
- K09: list files always go through `MergeableMerge`, so a ticket that changes or removes an existing list line is refused even when `develop` did not move. This is conservative and matches D52's "lines both added are kept".
- K09: `update-ref` with no refusal was pinned by the plan. Accepted for now, with the follow-up on checked-out branches.
- K11: an event is added to [`PROGRESS.md`](PROGRESS.md) only when its exact text is not there yet, so a second run leaves the file unchanged (AC3).
- K11: the pending K11 patch was applied unchanged and handed off again from the ticket's worktree. The test once reported blocked now passes.
- K12: one approved ticket counts as awaiting its finish only when it is not merged and its journal is complete. A group of several tickets still leaves such members out (follow-up).
- K12: `TicketGroupRunFactory` passes no host, so the configured Git host adapter is resolved with `GitCaller.AGENT`, which keeps the reserved operations refused.
- K13: the README's wording and its Mermaid flow follow the code of [`finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py), [`publish.py`](../../../src/hscaffold/module/ticket/finish/publish/publish.py) and [`rebuild.py`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py).
- K05/K10/K11/K13: the relayed user request (apply changes for T5.10 and T6.11) was addressed to the coordinator. Nothing was done for T6.11, which is correct under TKT-19.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`rebuild.py`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py), [`run.py`](../../../src/hscaffold/module/ticket/group/run/run.py), [`test_rebuild.py`](../../../tests/module/ticket/finish/rebuild/test_rebuild.py), [`test_run.py`](../../../tests/module/ticket/group/run/test_run.py) | `FinishRebuild.build` moves `refs/heads/feature/<ID>` with `update-ref` even when another checkout has that branch checked out. This happens in a group run when the ticket ran in its `TicketCheckout` worktree (`StartPlace.WORKTREE`), and when the main checkout itself is on `feature/<ID>`. That checkout's HEAD then moves to the new commit while its index and files stay as they were, so its `git status` no longer shows the ticket's real changes. No file is lost and a re-run reuses the commit. Either refuse the finish when the work branch is checked out somewhere else (for example, finish from the main checkout), or bring that checkout's index up to date. Add a test for each case. Owner: K09/K12. |
| [`rebuild.py`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py), [`finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py), [`test_repeat.py`](../../../tests/module/ticket/finish/finish/test_repeat.py) | `existing()` reuses the ticket's commit at the tip of the branch whenever that commit is not in the base, even when the ticket's own files changed in the checkout after a failed push. The next run then pushes a stale commit. Compare the tip's tree with the own changed files, and warn or rebuild when they differ. Owner: K09/K11. |
| [`finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py), [`README.md`](../../../src/hscaffold/module/ticket/README.md) | The commit and pull request events go into [`PROGRESS.md`](PROGRESS.md) after the commit is made. They never reach the ticket's commit, and they stay as an uncommitted change in the checkout once the ticket is merged. Either say so in the README's "Finishing a ticket", or decide how the record reaches `develop`. Owner: K11/K13. |
| [`finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py) | The finish does not run the checks again when the code changed since the last pass. It also does not refuse a list that holds another running ticket's file. Neither is an acceptance criterion of [`TICKET.md`](TICKET.md), but both are in the use case: record them for the ticket that owns verification and the start rule (T5.09/T5.11). Owner: K11. |
| [`run.py`](../../../src/hscaffold/module/ticket/group/run/run.py), [`test_run.py`](../../../tests/module/ticket/group/run/test_run.py) | A group run of several tickets still leaves out a member that is approved and complete but not merged, because `TicketGroup.resolve` and `StartRule` count it as done. Only `hscaffold ticket run <ID>` for one ticket reaches the finish. Extend the group resolution so that such members are finished too (the group work of T5.11). Owner: K12. |
| [`rebuild.py`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py) | [`rebuild.py`](../../../src/hscaffold/module/ticket/finish/rebuild/rebuild.py) is the only file of the engine's source with a module docstring. Move its text into the `Notes:` of the `FinishRebuild` class docstring. Owner: K09. |
| [`publish.py`](../../../src/hscaffold/module/ticket/finish/publish/publish.py) | The log formats `The Git host cannot push %s: %s` and `Could not %s on pull request %d: %s` do not end with a full stop. Add one. Owner: K10. |
