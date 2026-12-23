# 🎫 T5.03: Worktrees and hand-offs

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Gives each worker its own detached Git worktree beside the checkout, holding a copy of the checkout's uncommitted work.
- Saves a worker's result as an uncommitted binary patch plus a JSON record, never as a commit.
- Applies a wave's patches to the checkout in task order, refuses files a task does not own, and stops at the first patch that does not apply.
- Refuses commit, merge, rebase, stash, reset and push in an agent's command line, and records each attempt.
- Removes every worktree of a failed or killed run.

## 🏗️ How it works

1. **Run Git safely:** `GitProcess` runs Git with a list of arguments (no shell), `core.quotepath=false` and a timeout, so paths with spaces and non-ASCII letters work, in [`src/hscaffold/orchestrator/worktrees/processes/worktree_process.py:76`](../../../src/hscaffold/orchestrator/worktrees/processes/worktree_process.py#L76).
2. **Create a worktree:** `WorktreeFolder.create` runs `git worktree add --detach ... HEAD` in `.<repo>-hscaffold/<ticket>-<task>`, in [`src/hscaffold/orchestrator/worktrees/worktree.py:208`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L208).
3. **Copy the uncommitted work:** tracked changes go through `git diff --binary HEAD` and `git apply`, in [`src/hscaffold/orchestrator/worktrees/worktree.py:152`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L152), untracked files are copied as files ([`worktree.py:130`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L130)). The staged state is recorded with `write-tree` as the worker's base tree ([`worktree.py:231`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L231)), returned as a `Worktree` model ([`src/hscaffold/models/orchestrator/worktrees/worktree.py:21`](../../../src/hscaffold/models/orchestrator/worktrees/worktree.py#L21)).
4. **Guard the command line:** `GitGuard.check` splits a line into simple commands, looks through wrappers and `sh -c`, and on a reserved action appends a `GitRefusal` (task, action, UTC time, no command line) and raises, in [`src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py:210`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py#L210).
5. **Save the hand-off:** `HandoffFile.save` refuses a worktree whose HEAD moved ([`src/hscaffold/orchestrator/handoffs/handoff.py:146`](../../../src/hscaffold/orchestrator/handoffs/handoff.py#L146)), stages everything, diffs the base tree against the new tree ([`handoff.py:157`](../../../src/hscaffold/orchestrator/handoffs/handoff.py#L157)) and writes `<task>.patch` and `<task>.json` under `.git/hscaffold/<ticket>/pending/` ([`handoff.py:169`](../../../src/hscaffold/orchestrator/handoffs/handoff.py#L169)).
6. **Integrate the wave:** `WaveIntegration.integrate` takes the tasks in order, checks ownership of each patched file, allows a new file beside an owned one ([`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py:103`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py#L103)), refuses foreign files and carries on, runs `git apply --check` then `git apply`, and on a failure stops and lists the owners and the pending tasks, in [`handoff_integration.py:157`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py#L157). The outcome is an `IntegrationResult` ([`src/hscaffold/models/orchestrator/integration_results/integration_result.py:22`](../../../src/hscaffold/models/orchestrator/integration_results/integration_result.py#L22)).
7. **Clean up:** `remove_all` removes the worktrees Git lists and the folders a killed run left, prunes, and deletes the folder when empty; a second call removes nothing, in [`src/hscaffold/orchestrator/worktrees/worktree.py:260`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L260).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/models/orchestrator/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/orchestrator/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +77 | −0 |
| [`src/hscaffold/models/orchestrator/.graphify/graph.svg`](../../../src/hscaffold/models/orchestrator/.graphify/graph.svg) | Added | 🔄 generated | +3949 | −0 |
| [`src/hscaffold/models/orchestrator/README.md`](../../../src/hscaffold/models/orchestrator/README.md) | Added | [1-194](../../../src/hscaffold/models/orchestrator/README.md#L1) | +194 | −0 |
| [`src/hscaffold/models/orchestrator/__init__.py`](../../../src/hscaffold/models/orchestrator/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/orchestrator/git_refusals/__init__.py`](../../../src/hscaffold/models/orchestrator/git_refusals/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/orchestrator/git_refusals/enums.py`](../../../src/hscaffold/models/orchestrator/git_refusals/enums.py) | Added | [1-25](../../../src/hscaffold/models/orchestrator/git_refusals/enums.py#L1) | +25 | −0 |
| [`src/hscaffold/models/orchestrator/git_refusals/exceptions/__init__.py`](../../../src/hscaffold/models/orchestrator/git_refusals/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/orchestrator/git_refusals/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/orchestrator/git_refusals/exceptions/git_refusal_exceptions.py`](../../../src/hscaffold/models/orchestrator/git_refusals/exceptions/git_refusal_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/orchestrator/git_refusals/exceptions/git_refusal_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/orchestrator/git_refusals/git_refusal.py`](../../../src/hscaffold/models/orchestrator/git_refusals/git_refusal.py) | Added | [1-117](../../../src/hscaffold/models/orchestrator/git_refusals/git_refusal.py#L1) | +117 | −0 |
| [`src/hscaffold/models/orchestrator/handoffs/__init__.py`](../../../src/hscaffold/models/orchestrator/handoffs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/orchestrator/handoffs/enums.py`](../../../src/hscaffold/models/orchestrator/handoffs/enums.py) | Added | [1-19](../../../src/hscaffold/models/orchestrator/handoffs/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/models/orchestrator/handoffs/exceptions/__init__.py`](../../../src/hscaffold/models/orchestrator/handoffs/exceptions/__init__.py) | Added | [1-25](../../../src/hscaffold/models/orchestrator/handoffs/exceptions/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/models/orchestrator/handoffs/exceptions/handoff_exceptions.py`](../../../src/hscaffold/models/orchestrator/handoffs/exceptions/handoff_exceptions.py) | Added | [1-39](../../../src/hscaffold/models/orchestrator/handoffs/exceptions/handoff_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/models/orchestrator/handoffs/handoff.py`](../../../src/hscaffold/models/orchestrator/handoffs/handoff.py) | Added | [1-216](../../../src/hscaffold/models/orchestrator/handoffs/handoff.py#L1) | +216 | −0 |
| [`src/hscaffold/models/orchestrator/integration_results/__init__.py`](../../../src/hscaffold/models/orchestrator/integration_results/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/orchestrator/integration_results/exceptions/__init__.py`](../../../src/hscaffold/models/orchestrator/integration_results/exceptions/__init__.py) | Added | [1-23](../../../src/hscaffold/models/orchestrator/integration_results/exceptions/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/models/orchestrator/integration_results/exceptions/integration_result_exceptions.py`](../../../src/hscaffold/models/orchestrator/integration_results/exceptions/integration_result_exceptions.py) | Added | [1-35](../../../src/hscaffold/models/orchestrator/integration_results/exceptions/integration_result_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/models/orchestrator/integration_results/integration_result.py`](../../../src/hscaffold/models/orchestrator/integration_results/integration_result.py) | Added | [1-274](../../../src/hscaffold/models/orchestrator/integration_results/integration_result.py#L1) | +274 | −0 |
| [`src/hscaffold/models/orchestrator/worktrees/__init__.py`](../../../src/hscaffold/models/orchestrator/worktrees/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/orchestrator/worktrees/exceptions/__init__.py`](../../../src/hscaffold/models/orchestrator/worktrees/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/orchestrator/worktrees/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/orchestrator/worktrees/exceptions/worktree_exceptions.py`](../../../src/hscaffold/models/orchestrator/worktrees/exceptions/worktree_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/orchestrator/worktrees/exceptions/worktree_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/orchestrator/worktrees/worktree.py`](../../../src/hscaffold/models/orchestrator/worktrees/worktree.py) | Added | [1-153](../../../src/hscaffold/models/orchestrator/worktrees/worktree.py#L1) | +153 | −0 |
| [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) | Modified | [12-16](../../../src/hscaffold/orchestrator/README.md#L12), [20-23](../../../src/hscaffold/orchestrator/README.md#L20), [40-42](../../../src/hscaffold/orchestrator/README.md#L40), [49-50](../../../src/hscaffold/orchestrator/README.md#L49), [54-57](../../../src/hscaffold/orchestrator/README.md#L54), [61-63](../../../src/hscaffold/orchestrator/README.md#L61), [69-70](../../../src/hscaffold/orchestrator/README.md#L69), [73](../../../src/hscaffold/orchestrator/README.md#L73), [84-90](../../../src/hscaffold/orchestrator/README.md#L84), [115-164](../../../src/hscaffold/orchestrator/README.md#L115), [185-186](../../../src/hscaffold/orchestrator/README.md#L185), [199](../../../src/hscaffold/orchestrator/README.md#L199), [207-220](../../../src/hscaffold/orchestrator/README.md#L207), [249-251](../../../src/hscaffold/orchestrator/README.md#L249), [256-257](../../../src/hscaffold/orchestrator/README.md#L256), [259](../../../src/hscaffold/orchestrator/README.md#L259), [262](../../../src/hscaffold/orchestrator/README.md#L262) | +105 | −18 |
| [`src/hscaffold/orchestrator/handoffs/__init__.py`](../../../src/hscaffold/orchestrator/handoffs/__init__.py) | Added | [1](../../../src/hscaffold/orchestrator/handoffs/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/orchestrator/handoffs/exceptions/__init__.py`](../../../src/hscaffold/orchestrator/handoffs/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/orchestrator/handoffs/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/orchestrator/handoffs/exceptions/handoff_errors.py`](../../../src/hscaffold/orchestrator/handoffs/exceptions/handoff_errors.py) | Added | [1-30](../../../src/hscaffold/orchestrator/handoffs/exceptions/handoff_errors.py#L1) | +30 | −0 |
| [`src/hscaffold/orchestrator/handoffs/handoff.py`](../../../src/hscaffold/orchestrator/handoffs/handoff.py) | Added | [1-218](../../../src/hscaffold/orchestrator/handoffs/handoff.py#L1) | +218 | −0 |
| [`src/hscaffold/orchestrator/handoffs/integrations/__init__.py`](../../../src/hscaffold/orchestrator/handoffs/integrations/__init__.py) | Added | [1](../../../src/hscaffold/orchestrator/handoffs/integrations/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py) | Added | [1-218](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py#L1) | +218 | −0 |
| [`src/hscaffold/orchestrator/worktrees/__init__.py`](../../../src/hscaffold/orchestrator/worktrees/__init__.py) | Added | [1](../../../src/hscaffold/orchestrator/worktrees/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/orchestrator/worktrees/exceptions/__init__.py`](../../../src/hscaffold/orchestrator/worktrees/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/orchestrator/worktrees/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/orchestrator/worktrees/exceptions/worktree_errors.py`](../../../src/hscaffold/orchestrator/worktrees/exceptions/worktree_errors.py) | Added | [1-26](../../../src/hscaffold/orchestrator/worktrees/exceptions/worktree_errors.py#L1) | +26 | −0 |
| [`src/hscaffold/orchestrator/worktrees/guards/__init__.py`](../../../src/hscaffold/orchestrator/worktrees/guards/__init__.py) | Added | [1](../../../src/hscaffold/orchestrator/worktrees/guards/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py) | Added | [1-228](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py#L1) | +228 | −0 |
| [`src/hscaffold/orchestrator/worktrees/processes/__init__.py`](../../../src/hscaffold/orchestrator/worktrees/processes/__init__.py) | Added | [1](../../../src/hscaffold/orchestrator/worktrees/processes/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/orchestrator/worktrees/processes/worktree_process.py`](../../../src/hscaffold/orchestrator/worktrees/processes/worktree_process.py) | Added | [1-165](../../../src/hscaffold/orchestrator/worktrees/processes/worktree_process.py#L1) | +165 | −0 |
| [`src/hscaffold/orchestrator/worktrees/worktree.py`](../../../src/hscaffold/orchestrator/worktrees/worktree.py) | Added | [1-284](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L1) | +284 | −0 |
| [`tests/models/orchestrator/git_refusals/test_enums.py`](../../../tests/models/orchestrator/git_refusals/test_enums.py) | Added | [1-40](../../../tests/models/orchestrator/git_refusals/test_enums.py#L1) | +40 | −0 |
| [`tests/models/orchestrator/git_refusals/test_git_refusal.py`](../../../tests/models/orchestrator/git_refusals/test_git_refusal.py) | Added | [1-130](../../../tests/models/orchestrator/git_refusals/test_git_refusal.py#L1) | +130 | −0 |
| [`tests/models/orchestrator/handoffs/test_enums.py`](../../../tests/models/orchestrator/handoffs/test_enums.py) | Added | [1-26](../../../tests/models/orchestrator/handoffs/test_enums.py#L1) | +26 | −0 |
| [`tests/models/orchestrator/handoffs/test_handoff.py`](../../../tests/models/orchestrator/handoffs/test_handoff.py) | Added | [1-170](../../../tests/models/orchestrator/handoffs/test_handoff.py#L1) | +170 | −0 |
| [`tests/models/orchestrator/integration_results/test_integration_result.py`](../../../tests/models/orchestrator/integration_results/test_integration_result.py) | Added | [1-151](../../../tests/models/orchestrator/integration_results/test_integration_result.py#L1) | +151 | −0 |
| [`tests/models/orchestrator/worktrees/test_worktree.py`](../../../tests/models/orchestrator/worktrees/test_worktree.py) | Added | [1-170](../../../tests/models/orchestrator/worktrees/test_worktree.py#L1) | +170 | −0 |
| [`tests/orchestrator/conftest.py`](../../../tests/orchestrator/conftest.py) | Added | [1-33](../../../tests/orchestrator/conftest.py#L1) | +33 | −0 |
| [`tests/orchestrator/handoffs/integrations/test_handoff_integration.py`](../../../tests/orchestrator/handoffs/integrations/test_handoff_integration.py) | Added | [1-131](../../../tests/orchestrator/handoffs/integrations/test_handoff_integration.py#L1) | +131 | −0 |
| [`tests/orchestrator/handoffs/test_handoff.py`](../../../tests/orchestrator/handoffs/test_handoff.py) | Added | [1-172](../../../tests/orchestrator/handoffs/test_handoff.py#L1) | +172 | −0 |
| [`tests/orchestrator/worktrees/guards/test_worktree_guard.py`](../../../tests/orchestrator/worktrees/guards/test_worktree_guard.py) | Added | [1-111](../../../tests/orchestrator/worktrees/guards/test_worktree_guard.py#L1) | +111 | −0 |
| [`tests/orchestrator/worktrees/processes/test_worktree_process.py`](../../../tests/orchestrator/worktrees/processes/test_worktree_process.py) | Added | [1-53](../../../tests/orchestrator/worktrees/processes/test_worktree_process.py#L1) | +53 | −0 |
| [`tests/orchestrator/worktrees/test_worktree.py`](../../../tests/orchestrator/worktrees/test_worktree.py) | Added | [1-186](../../../tests/orchestrator/worktrees/test_worktree.py#L1) | +186 | −0 |
| **49 files** | | | **+7906** | **−18** |
<!-- /changes -->

- [`src/hscaffold/models/orchestrator/`](../../../src/hscaffold/models/orchestrator/): the Pydantic models `Worktree`, `GitRefusal` with `GitAction`, `Handoff` with `HandoffStatus`, and `IntegrationResult`, with their exceptions (D37), a README and a code graph.
- [`src/hscaffold/orchestrator/worktrees/processes/worktree_process.py`](../../../src/hscaffold/orchestrator/worktrees/processes/worktree_process.py): `GitProcess`, lines [`14-165`](../../../src/hscaffold/orchestrator/worktrees/processes/worktree_process.py#L14-L165).
- [`src/hscaffold/orchestrator/worktrees/worktree.py`](../../../src/hscaffold/orchestrator/worktrees/worktree.py): `WorktreeFolder`, create, remove and remove_all, lines [`19-284`](../../../src/hscaffold/orchestrator/worktrees/worktree.py#L19-L284).
- [`src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py): `GitGuard`, lines [`16-228`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py#L16-L228).
- [`src/hscaffold/orchestrator/handoffs/handoff.py`](../../../src/hscaffold/orchestrator/handoffs/handoff.py): `HandoffFile`, save, load and remove, lines [`26-218`](../../../src/hscaffold/orchestrator/handoffs/handoff.py#L26-L218).
- [`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py): `WaveIntegration`, lines [`14-218`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py#L14-L218).
- [`src/hscaffold/orchestrator/worktrees/exceptions/worktree_errors.py`](../../../src/hscaffold/orchestrator/worktrees/exceptions/worktree_errors.py) and [`src/hscaffold/orchestrator/handoffs/exceptions/handoff_errors.py`](../../../src/hscaffold/orchestrator/handoffs/exceptions/handoff_errors.py): the error families.
- [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md): updated to describe worktrees and hand-offs.
- [`tests/orchestrator/conftest.py`](../../../tests/orchestrator/conftest.py): the sample repository fixture, in a folder with spaces and accents.
- [`tests/orchestrator/`](../../../tests/orchestrator/) and [`tests/models/orchestrator/`](../../../tests/models/orchestrator/): tests of each class and model.

## 🧪 How to test it

```bash
uv run pytest tests/orchestrator tests/models/orchestrator -n 2
uv run pytest tests/conventions -n 2
```

The first runs the worktree, guard, hand-off and integration tests on a real temporary repository; the second checks the code conventions.

## 🧾 Evidence

- [Pytest](tests-evidences/pytest.txt): 7184 passed.
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Mypy](tests-evidences/mypy.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt): the changes pass merged onto `origin/develop`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket references](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): clean.
- [Verdict](tests-evidences/verdict.json): all checks passed.

## 🧐 Assumptions accepted

- The worktree folder `<parent>/.<repository>-hscaffold/` and the patch location `.git/hscaffold/<ID>/pending/<task>.patch` are Proposed in REQ-T06-04 and E-F5-04. The ticket keeps them as stated.
- BR-F5-03 and UC-F5-04 are linked because the hand-off and business-rule pages cite them.
- A conflict stops the wave and is reported to the owner of the file. Running the integrator agent waits for T5.02.
- The refusal is an engine check (GitGuard) plus the HEAD check at hand-off. The permissions and guards generated by the adapters are not criteria here.
- This ticket removes every worktree of a failed run. Keeping the last worktree of an unintegrated task belongs to T5.24.
- The platforms budget is linked because the roadmap row says paths with spaces must work on Windows.
- A `GitRefusal` kept in `GitGuard.refusals` is the event that records an attempt, until the journal of T5.04 stores it.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py), [`tests/orchestrator/worktrees/guards/test_worktree_guard.py`](../../../tests/orchestrator/worktrees/guards/test_worktree_guard.py) | GitGuard is a word-by-word check and some shapes get past it: `git -c alias.ci=commit ci`, `eval git push` and a backtick substitution. Refuse `-c alias.*`, add `eval` to the wrappers, treat backticks as a separator, and test each. The HEAD check in HandoffFile.save still catches commit, merge, rebase and reset, and nothing calls the guard until T5.07. |
| [`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py), [`tests/orchestrator/handoffs/integrations/test_handoff_integration.py`](../../../tests/orchestrator/handoffs/integrations/test_handoff_integration.py) | `integrate` never reads a hand-off's `status`, so a blocked or failed one is applied like a done one. Integrate only done hand-offs and report the others, or state that the caller (T5.07) passes only done tasks, and test the choice. |
| [`src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py), [`tests/orchestrator/handoffs/integrations/test_handoff_integration.py`](../../../tests/orchestrator/handoffs/integrations/test_handoff_integration.py) | `_is_appended` accepts a new file only in the exact folder of an owned file, while the specifications say "under its own folders". Align it, or record the stricter rule as an assumption. |
| [`src/hscaffold/orchestrator/worktrees/worktree.py`](../../../src/hscaffold/orchestrator/worktrees/worktree.py), [`tests/orchestrator/worktrees/test_worktree.py`](../../../tests/orchestrator/worktrees/test_worktree.py) | `_copy_tracked` writes `<ticket>-<task>.patch` in the worktree folder. A run killed before the unlink leaves it, `remove_all` collects folders only, and the folder is never deleted. Delete the ticket's stray patches too, and test it. |
| [`worktree_process.py`](../../../src/hscaffold/orchestrator/worktrees/processes/worktree_process.py), [`worktree_guard.py`](../../../src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py), [`worktree.py`](../../../src/hscaffold/orchestrator/worktrees/worktree.py), [`handoff.py`](../../../src/hscaffold/orchestrator/handoffs/handoff.py), [`handoff_integration.py`](../../../src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py), [`README.md`](../../../src/hscaffold/orchestrator/README.md) | File names do not match class names (GitProcess, GitGuard, WorktreeFolder, HandoffFile, WaveIntegration), and `WorktreeFolder.remove` and `HandoffFile.remove` share a name with no base class. Rename the files or classes, or one `remove`. |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md), [`src/hscaffold/models/orchestrator/README.md`](../../../src/hscaffold/models/orchestrator/README.md) | Point 8 of the first still describes only the task graph and fixed commands, the second does not mention `models/orchestrator/`, and the status note of the third says the worktrees and hand-offs are run by later tickets. Update all three (TKT-29). |
