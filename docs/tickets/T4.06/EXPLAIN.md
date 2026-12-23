# 🎫 T4.06: Plain Git adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `git.host: plain` now has an adapter: it pushes, lists and deletes branches with Git alone, with no hosting account.
- Every hosting call (pull request, label, automerge, check status, protection, issue form, workflow, milestones, release) answers "off" with its feature name. Each feature is logged once at `INFO` per adapter instance.
- With no remote, a push or a delete does nothing and says so. With a pull request asked for, the answer carries the Git commands a person types to merge.
- The done check works from the repository: `base_branch` and `is_merged` read the development branch and the ancestry of a branch.
- The generic contract suite of T4.02 runs on it against a local bare repository, offline.

## 🏗️ How it works

1. **Registration:** `plain` is an entry of the `hscaffold.git_hosts` group, so the registry and the contract suite find it, in [`pyproject.toml:25`](../../../pyproject.toml#L25).
2. **Building the adapter:** `PlainGitAdapter` takes the usual `(config, caller)` plus an optional `root` (the current folder by default) and `executable`. It builds a `PlainRepository` and runs no Git, in [`src/hscaffold/adapter/git/plain/plain.py:63-84`](../../../src/hscaffold/adapter/git/plain/plain.py#L63-L84).
3. **Running Git:** `PlainRepository._run` builds a command with `GitCommandFactory`, so no process is started by hand, and `_execute` drives it with `asyncio.run` on a one-worker thread, whether or not the caller has an event loop. A missing Git or a timeout becomes `SEGitHostUnreachableError`, in [`src/hscaffold/adapter/git/plain/repository/repository.py:60-98`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L60-L98).
4. **Choosing the remote:** `remote()` gives `origin` when listed, else the first name in sorted order, else `None`, in [`repository.py:154-176`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L154-L176).
5. **Answering "off":** every hosting method calls `off(operation)`. `feature()` maps the operation to a capability value or to the pinned `FEATURES`; `off()` logs `INFO` the first time a feature is met and `DEBUG` after, and never calls `degrade()`, which warns, in [`plain.py:220-263`](../../../src/hscaffold/adapter/git/plain/plain.py#L220-L263). The off answers are in [`plain.py:338-543`](../../../src/hscaffold/adapter/git/plain/plain.py#L338-L543).
6. **Merge by hand:** `open_pull_request` and `find_pull_request` give `merge_instructions(branch)` as the "instead" of their off answer, in [`plain.py:265-277`](../../../src/hscaffold/adapter/git/plain/plain.py#L265-L277) and [`plain.py:365-391`](../../../src/hscaffold/adapter/git/plain/plain.py#L365-L391).
7. **Pushing and deleting:** the base class refuses long-lived branches; `_push_branch` and `_delete_branch` then degrade without a remote (nothing raised, `off` false) or call the repository, in [`plain.py:133-166`](../../../src/hscaffold/adapter/git/plain/plain.py#L133-L166).
8. **Guarding the branch name:** `push` and `delete` first run `git check-ref-format` on `refs/heads/<branch>` and refuse a bad name, so `refs/heads/main` or `x:develop` cannot reach a long-lived branch. Git then pushes the full `refs/heads/` reference, in [`repository.py:113-128`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L113-L128), [`repository.py:251-272`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L251-L272) and [`repository.py:274-291`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L274-L291).
9. **Listing:** `list_branches` asks the remote and falls back to the local branches, with a warning, when it is unreachable, in [`plain.py:323-336`](../../../src/hscaffold/adapter/git/plain/plain.py#L323-L336) and [`repository.py:218-249`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L218-L249).
10. **Done check:** `base_branch` takes the development branch, else the main one, local or `<remote>/<name>`. `is_merged` resolves both names the same way, then asks `git merge-base --is-ancestor`, in [`plain.py:279-321`](../../../src/hscaffold/adapter/git/plain/plain.py#L279-L321) and [`repository.py:293-316`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L293-L316).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [25](../../../pyproject.toml#L25) | +1 | −0 |
| [`src/hscaffold/adapter/git/plain/README.md`](../../../src/hscaffold/adapter/git/plain/README.md) | Modified | [1-3](../../../src/hscaffold/adapter/git/plain/README.md#L1), [5-10](../../../src/hscaffold/adapter/git/plain/README.md#L5), [12-171](../../../src/hscaffold/adapter/git/plain/README.md#L12) | +169 | −3 |
| [`src/hscaffold/adapter/git/plain/plain.py`](../../../src/hscaffold/adapter/git/plain/plain.py) | Added | [1-543](../../../src/hscaffold/adapter/git/plain/plain.py#L1) | +543 | −0 |
| [`src/hscaffold/adapter/git/plain/repository/__init__.py`](../../../src/hscaffold/adapter/git/plain/repository/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/plain/repository/repository.py`](../../../src/hscaffold/adapter/git/plain/repository/repository.py) | Added | [1-316](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L1) | +316 | −0 |
| [`tests/adapter/git/plain/repository/conftest.py`](../../../tests/adapter/git/plain/repository/conftest.py) | Added | [1-58](../../../tests/adapter/git/plain/repository/conftest.py#L1) | +58 | −0 |
| [`tests/adapter/git/plain/repository/test_repository.py`](../../../tests/adapter/git/plain/repository/test_repository.py) | Added | [1-196](../../../tests/adapter/git/plain/repository/test_repository.py#L1) | +196 | −0 |
| [`tests/adapter/git/plain/test_plain.py`](../../../tests/adapter/git/plain/test_plain.py) | Added | [1-201](../../../tests/adapter/git/plain/test_plain.py#L1) | +201 | −0 |
| [`tests/contract/.graphify/GRAPH_REPORT.md`](../../../tests/contract/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +64 | −58 |
| [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg) | Modified | 🔄 generated | +18168 | −16024 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [29-30](../../../tests/contract/README.md#L29), [204-208](../../../tests/contract/README.md#L204), [306-321](../../../tests/contract/README.md#L306), [412-414](../../../tests/contract/README.md#L412), [466-471](../../../tests/contract/README.md#L466), [517-521](../../../tests/contract/README.md#L517), [543-546](../../../tests/contract/README.md#L543) | +41 | −3 |
| [`tests/contract/git/host/plain/conftest.py`](../../../tests/contract/git/host/plain/conftest.py) | Added | [1-136](../../../tests/contract/git/host/plain/conftest.py#L1) | +136 | −0 |
| [`tests/contract/git/host/plain/test_branches.py`](../../../tests/contract/git/host/plain/test_branches.py) | Added | [1-97](../../../tests/contract/git/host/plain/test_branches.py#L1) | +97 | −0 |
| [`tests/contract/git/host/plain/test_contract.py`](../../../tests/contract/git/host/plain/test_contract.py) | Added | [1-143](../../../tests/contract/git/host/plain/test_contract.py#L1) | +143 | −0 |
| [`tests/contract/git/host/plain/test_done.py`](../../../tests/contract/git/host/plain/test_done.py) | Added | [1-96](../../../tests/contract/git/host/plain/test_done.py#L1) | +96 | −0 |
| [`tests/contract/git/host/plain/test_offline.py`](../../../tests/contract/git/host/plain/test_offline.py) | Added | [1-30](../../../tests/contract/git/host/plain/test_offline.py#L1) | +30 | −0 |
| [`tests/contract/git/host/plain/test_push.py`](../../../tests/contract/git/host/plain/test_push.py) | Added | [1-93](../../../tests/contract/git/host/plain/test_push.py#L1) | +93 | −0 |
| [`tests/setup/wizard/step/git/test_step.py`](../../../tests/setup/wizard/step/git/test_step.py) | Modified | [47-50](../../../tests/setup/wizard/step/git/test_step.py#L47) | +4 | −1 |
| **18 files** | | | **+20356** | **−16089** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`25`](../../../pyproject.toml#L25): registers `plain` in `hscaffold.git_hosts`.
- [`src/hscaffold/adapter/git/plain/plain.py`](../../../src/hscaffold/adapter/git/plain/plain.py): the adapter, lines [`28-84`](../../../src/hscaffold/adapter/git/plain/plain.py#L28-L84) for its constants and constructor, the rest for the off answers, the push, delete, listing and done check.
- [`src/hscaffold/adapter/git/plain/repository/repository.py`](../../../src/hscaffold/adapter/git/plain/repository/repository.py) and its [`__init__.py`](../../../src/hscaffold/adapter/git/plain/repository/__init__.py): every Git call, so the adapter holds no process code.
- [`src/hscaffold/adapter/git/plain/README.md`](../../../src/hscaffold/adapter/git/plain/README.md) and [`tests/contract/README.md`](../../../tests/contract/README.md), with the redrawn graph of [`tests/contract/.graphify/GRAPH_REPORT.md`](../../../tests/contract/.graphify/GRAPH_REPORT.md) and [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg): the folder documentation (TKT-29).
- [`tests/adapter/git/plain/repository/test_repository.py`](../../../tests/adapter/git/plain/repository/test_repository.py) and [`conftest.py`](../../../tests/adapter/git/plain/repository/conftest.py): unit tests on real repositories in `tmp_path`, including the two tests that other spellings of a long-lived branch change nothing (lines [`136`](../../../tests/adapter/git/plain/repository/test_repository.py#L136) and [`147`](../../../tests/adapter/git/plain/repository/test_repository.py#L147)).
- [`tests/adapter/git/plain/test_plain.py`](../../../tests/adapter/git/plain/test_plain.py): the off answers, feature names and once-per-run report, class at line [`76`](../../../tests/adapter/git/plain/test_plain.py#L76).
- [`tests/contract/git/host/plain/`](../../../tests/contract/git/host/plain/conftest.py): the contract suite ([`test_contract.py`](../../../tests/contract/git/host/plain/test_contract.py), [`test_push.py`](../../../tests/contract/git/host/plain/test_push.py), [`test_branches.py`](../../../tests/contract/git/host/plain/test_branches.py), [`test_done.py`](../../../tests/contract/git/host/plain/test_done.py), [`test_offline.py`](../../../tests/contract/git/host/plain/test_offline.py)). The `offline` fixture, [`conftest.py:103-129`](../../../tests/contract/git/host/plain/conftest.py#L103-L129), refuses connections to any address but the loopback.
- [`tests/setup/wizard/step/git/test_step.py`](../../../tests/setup/wizard/step/git/test_step.py), lines [`47-50`](../../../tests/setup/wizard/step/git/test_step.py#L47-L50): the test of a host without an adapter now runs on a registry with no entries, since every host has an adapter once `plain` exists (plan change approved by the person).

## 🧪 How to test it

```bash
uv run pytest tests/adapter/git/plain -n 2
uv run pytest tests/contract/git/host/plain -n 2
uv run pytest tests/setup/wizard/step/git/test_step.py -n 2
uv run pytest tests/convention -n 2
```

The first two run the unit tests and the contract suite offline. The third checks the wizard change. The last checks the file shape rules.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 12817 passed, 16 skipped on Linux.
- [pytest of the harness](tests-evidences/pytest-harness.txt): the harness suite.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [onto develop](tests-evidences/onto-develop.txt): the ticket's changes merged onto `origin/develop`.
- [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md).
- [review findings](tests-evidences/review-findings.json) and [verdict](tests-evidences/verdict.json): passed. Windows and macOS are not run yet.

## 🧐 Assumptions accepted

- The wizard test of a host without an adapter runs on a real registry with no Git host entries: plan change approved by the person on 2026-12-15, with no mock.
- Once per run means once per adapter instance: the report across the engine belongs to later commands.
- `pipeline_files` answers off rather than an empty list, as the T4.02 contract requires.
- A missing remote is a degradation, not a feature that is off.
- `origin` is used first, else the first remote by name: the specifications name none.
- A squash merge is not detected by `is_merged`: the answer stays on the safe side.
- The board publish message and the doctor listing are left to their own tickets, as TICKET.md says.
- The Degradation value and the Off answer are taken as I-T03-01 proposes them, to be confirmed by the owner.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/adapter/git/plain/README.md`](../../../src/hscaffold/adapter/git/plain/README.md) and [`tests/contract/README.md`](../../../tests/contract/README.md) | Owner K06. The plain README (line [153](../../../src/hscaffold/adapter/git/plain/README.md#L153)) and the paragraph of the contract README (line [518](../../../tests/contract/README.md#L518)) say the `offline` fixture makes any socket connection an error. Loopback now passes: write "any connection to an address other than the loopback". In the plain README, change `PlainRepository` from 15 to 16 edges, as the redrawn graph report counts, and say in step 8 that an invalid branch name is refused before Git pushes or deletes. |
| [`src/hscaffold/adapter/git/plain/repository/repository.py`](../../../src/hscaffold/adapter/git/plain/repository/repository.py) and [`tests/adapter/git/plain/repository/test_repository.py`](../../../tests/adapter/git/plain/repository/test_repository.py) | Owner K04 (code), K01 (tests). `delete()` (line [286](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L286)) lists the remote's branches first, so deleting on an unreachable remote raises `SEGitHostUnreachableError` with the operation `list_branches`, not `delete_branch`. Let `branches()` take the operation to name in its error, and test a delete on a missing remote. Also complete two `Raises` sections: `push()` is refused for an invalid name too, and `delete()` is unreachable when the listing fails, not only when Git cannot run. |
