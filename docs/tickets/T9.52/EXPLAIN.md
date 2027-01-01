# 🎫 T9.52: Propose an override upwards

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A person can propose an override upwards: a personal agent brief to the project, or a project override to the company configuration or the engine.
- The proposal carries figures that compare the tickets the override shaped with the other tickets of the same period. Only ticket IDs and measures appear.
- It is refused when the path is not valid at the target, a company key is locked, a control of the person would be replaced, or the safety scan finds something.
- For the project or the company it opens a pull request after a confirmation. For the engine it only prints the proposal and the address of a new issue.
- The command is built and tested on its own Typer application, but it is **not yet registered in the installed `hscaffold` command and has no skill** (see Follow-ups).

## 🏗️ How it works

1. **Command:** `override propose` takes the path, `--to`, `--dry-run` and `--yes`, and runs the proposer through `asyncio.run`, in [`src/hscaffold/command/lifecycle/override/override.py:72`](../../../src/hscaffold/command/lifecycle/override/override.py#L72). The group is added by [`src/hscaffold/command/lifecycle/override/override.py:61`](../../../src/hscaffold/command/lifecycle/override/override.py#L61).
2. **Error boundary:** `propose` turns any `SEException` into a printed cause, next step and exit code, in [`src/hscaffold/module/lifecycle/override/propose/propose.py:451`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L451). The flow itself starts at [`src/hscaffold/module/lifecycle/override/propose/propose.py:329`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L329).
3. **Read the override:** the source finds which overrides folder the file is below (personal or project), in [`src/hscaffold/module/lifecycle/override/source/source.py:85`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L85), refuses a symbolic link or a non-file, in [`src/hscaffold/module/lifecycle/override/source/source.py:169`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L169), and hashes its bytes, in [`src/hscaffold/module/lifecycle/override/source/source.py:193`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L193). The proposer then requires UTF-8, in [`src/hscaffold/module/lifecycle/override/propose/propose.py:157`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L157).
4. **Measure:** the run journals are read and those whose task records hold the hash form the shaped side; the others are the tickets with a step started in the same period, in [`src/hscaffold/module/lifecycle/override/figure/figure.py:149`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py#L149). Each side sums time, tokens and cost, in [`src/hscaffold/module/lifecycle/override/figure/figure.py:116`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py#L116). Rework rounds and review findings are never filled, so they read "not known".
5. **Company configuration:** for the project or company level, `extends` is read and the company configuration loaded; the company level requires it, in [`src/hscaffold/module/lifecycle/override/propose/propose.py:350-353`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L350-L353).
6. **Check and map:** the locked key is checked first, then the target path is computed, then all checks run, in [`src/hscaffold/module/lifecycle/override/propose/propose.py:354-356`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L354-L356). The mapping is in [`src/hscaffold/module/lifecycle/override/source/source.py:204`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L204); a control (hooks or settings file) may only be extended, in [`src/hscaffold/module/lifecycle/override/check/check.py:69`](../../../src/hscaffold/module/lifecycle/override/check/check.py#L69), and the safety scan must find nothing, in [`src/hscaffold/module/lifecycle/override/check/check.py:98`](../../../src/hscaffold/module/lifecycle/override/check/check.py#L98).
7. **Build the proposal:** one branch per level, in [`src/hscaffold/module/lifecycle/override/propose/propose.py:366-405`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L366-L405). The engine compares with its packaged template and reads the issue address from the package metadata; the project compares with `origin`'s development branch; the company is cloned into a temporary folder first. The result is a frozen [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py:29`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py#L29).
8. **Preview and settle:** the preview is shown, in [`src/hscaffold/module/lifecycle/override/view/view.py:174`](../../../src/hscaffold/module/lifecycle/override/view/view.py#L174). A dry run stops; the engine prints the issue address; otherwise the person confirms (default no) or `--yes` is given, in [`src/hscaffold/module/lifecycle/override/propose/propose.py:289`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L289). Unattended without `--yes` exits with 1, a declined answer with 0.
9. **Publish:** the branch must not exist yet; it is created from `origin/<base>` in a temporary worktree, the override is written and committed, pushed, and its pull request opened, in [`src/hscaffold/module/lifecycle/override/publish/publish.py:246`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py#L246) and [`src/hscaffold/module/lifecycle/override/publish/publish.py:191`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py#L191). On any failure the worktree and the local branch are removed. Nothing here merges.

```mermaid
sequenceDiagram
    participant C as OverrideCommand
    participant P as OverrideProposer
    participant S as OverrideSource
    participant F as OverrideFigures
    participant K as OverrideCheck
    participant V as OverrideView
    participant U as OverridePublish
    C->>P: propose(path, level, dry_run, yes)
    P->>S: kind, relative path, bytes, hash
    P->>F: figures(hash)
    P->>K: locked key
    P->>S: target path
    P->>K: controls and safety scan
    P->>V: show preview
    P->>U: publish (project or company, once confirmed)
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/lifecycle/override/__init__.py`](../../../src/hscaffold/command/lifecycle/override/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/lifecycle/override/override.py`](../../../src/hscaffold/command/lifecycle/override/override.py) | Added | [1-91](../../../src/hscaffold/command/lifecycle/override/override.py#L1) | +91 | −0 |
| [`src/hscaffold/model/module/lifecycle/README.md`](../../../src/hscaffold/model/module/lifecycle/README.md) | Modified | [467-514](../../../src/hscaffold/model/module/lifecycle/README.md#L467), [583-593](../../../src/hscaffold/model/module/lifecycle/README.md#L583) | +59 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/__init__.py`](../../../src/hscaffold/model/module/lifecycle/override/__init__.py) | Added | [1](../../../src/hscaffold/model/module/lifecycle/override/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/enums.py`](../../../src/hscaffold/model/module/lifecycle/override/enums.py) | Added | [1-19](../../../src/hscaffold/model/module/lifecycle/override/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/figure/__init__.py`](../../../src/hscaffold/model/module/lifecycle/override/figure/__init__.py) | Added | [1](../../../src/hscaffold/model/module/lifecycle/override/figure/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/figure/exception/__init__.py`](../../../src/hscaffold/model/module/lifecycle/override/figure/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/lifecycle/override/figure/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/figure/exception/proposal_figures_exceptions.py`](../../../src/hscaffold/model/module/lifecycle/override/figure/exception/proposal_figures_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/module/lifecycle/override/figure/exception/proposal_figures_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/figure/figure.py`](../../../src/hscaffold/model/module/lifecycle/override/figure/figure.py) | Added | [1-101](../../../src/hscaffold/model/module/lifecycle/override/figure/figure.py#L1) | +101 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/proposal/__init__.py`](../../../src/hscaffold/model/module/lifecycle/override/proposal/__init__.py) | Added | [1](../../../src/hscaffold/model/module/lifecycle/override/proposal/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/proposal/exception/__init__.py`](../../../src/hscaffold/model/module/lifecycle/override/proposal/exception/__init__.py) | Added | [1-33](../../../src/hscaffold/model/module/lifecycle/override/proposal/exception/__init__.py#L1) | +33 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/proposal/exception/override_proposal_exceptions.py`](../../../src/hscaffold/model/module/lifecycle/override/proposal/exception/override_proposal_exceptions.py) | Added | [1-56](../../../src/hscaffold/model/module/lifecycle/override/proposal/exception/override_proposal_exceptions.py#L1) | +56 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py) | Added | [1-307](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py#L1) | +307 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/side/__init__.py`](../../../src/hscaffold/model/module/lifecycle/override/side/__init__.py) | Added | [1](../../../src/hscaffold/model/module/lifecycle/override/side/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/side/exception/__init__.py`](../../../src/hscaffold/model/module/lifecycle/override/side/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/lifecycle/override/side/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/side/exception/figure_side_exceptions.py`](../../../src/hscaffold/model/module/lifecycle/override/side/exception/figure_side_exceptions.py) | Added | [1-32](../../../src/hscaffold/model/module/lifecycle/override/side/exception/figure_side_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/model/module/lifecycle/override/side/side.py`](../../../src/hscaffold/model/module/lifecycle/override/side/side.py) | Added | [1-190](../../../src/hscaffold/model/module/lifecycle/override/side/side.py#L1) | +190 | −0 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [574-636](../../../src/hscaffold/module/lifecycle/README.md#L574), [799-813](../../../src/hscaffold/module/lifecycle/README.md#L799) | +78 | −0 |
| [`src/hscaffold/module/lifecycle/override/__init__.py`](../../../src/hscaffold/module/lifecycle/override/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/override/check/__init__.py`](../../../src/hscaffold/module/lifecycle/override/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/override/check/check.py`](../../../src/hscaffold/module/lifecycle/override/check/check.py) | Added | [1-157](../../../src/hscaffold/module/lifecycle/override/check/check.py#L1) | +157 | −0 |
| [`src/hscaffold/module/lifecycle/override/exception/__init__.py`](../../../src/hscaffold/module/lifecycle/override/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/module/lifecycle/override/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/module/lifecycle/override/exception/propose_errors.py`](../../../src/hscaffold/module/lifecycle/override/exception/propose_errors.py) | Added | [1-36](../../../src/hscaffold/module/lifecycle/override/exception/propose_errors.py#L1) | +36 | −0 |
| [`src/hscaffold/module/lifecycle/override/figure/__init__.py`](../../../src/hscaffold/module/lifecycle/override/figure/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/override/figure/figure.py`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py) | Added | [1-174](../../../src/hscaffold/module/lifecycle/override/figure/figure.py#L1) | +174 | −0 |
| [`src/hscaffold/module/lifecycle/override/propose/__init__.py`](../../../src/hscaffold/module/lifecycle/override/propose/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/override/propose/propose.py`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py) | Added | [1-469](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L1) | +469 | −0 |
| [`src/hscaffold/module/lifecycle/override/publish/__init__.py`](../../../src/hscaffold/module/lifecycle/override/publish/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/override/publish/publish.py`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py) | Added | [1-276](../../../src/hscaffold/module/lifecycle/override/publish/publish.py#L1) | +276 | −0 |
| [`src/hscaffold/module/lifecycle/override/source/__init__.py`](../../../src/hscaffold/module/lifecycle/override/source/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/override/source/source.py`](../../../src/hscaffold/module/lifecycle/override/source/source.py) | Added | [1-233](../../../src/hscaffold/module/lifecycle/override/source/source.py#L1) | +233 | −0 |
| [`src/hscaffold/module/lifecycle/override/view/__init__.py`](../../../src/hscaffold/module/lifecycle/override/view/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/override/view/view.py`](../../../src/hscaffold/module/lifecycle/override/view/view.py) | Added | [1-185](../../../src/hscaffold/module/lifecycle/override/view/view.py#L1) | +185 | −0 |
| [`tests/command/lifecycle/override/test_override.py`](../../../tests/command/lifecycle/override/test_override.py) | Added | [1-140](../../../tests/command/lifecycle/override/test_override.py#L1) | +140 | −0 |
| [`tests/model/module/lifecycle/override/figure/test_figure.py`](../../../tests/model/module/lifecycle/override/figure/test_figure.py) | Added | [1-92](../../../tests/model/module/lifecycle/override/figure/test_figure.py#L1) | +92 | −0 |
| [`tests/model/module/lifecycle/override/proposal/test_proposal.py`](../../../tests/model/module/lifecycle/override/proposal/test_proposal.py) | Added | [1-250](../../../tests/model/module/lifecycle/override/proposal/test_proposal.py#L1) | +250 | −0 |
| [`tests/model/module/lifecycle/override/side/test_side.py`](../../../tests/model/module/lifecycle/override/side/test_side.py) | Added | [1-130](../../../tests/model/module/lifecycle/override/side/test_side.py#L1) | +130 | −0 |
| [`tests/model/module/lifecycle/override/test_enums.py`](../../../tests/model/module/lifecycle/override/test_enums.py) | Added | [1-29](../../../tests/model/module/lifecycle/override/test_enums.py#L1) | +29 | −0 |
| [`tests/module/lifecycle/override/check/test_check.py`](../../../tests/module/lifecycle/override/check/test_check.py) | Added | [1-118](../../../tests/module/lifecycle/override/check/test_check.py#L1) | +118 | −0 |
| [`tests/module/lifecycle/override/exception/test_propose_errors.py`](../../../tests/module/lifecycle/override/exception/test_propose_errors.py) | Added | [1-53](../../../tests/module/lifecycle/override/exception/test_propose_errors.py#L1) | +53 | −0 |
| [`tests/module/lifecycle/override/figure/helpers.py`](../../../tests/module/lifecycle/override/figure/helpers.py) | Added | [1-66](../../../tests/module/lifecycle/override/figure/helpers.py#L1) | +66 | −0 |
| [`tests/module/lifecycle/override/figure/test_figure.py`](../../../tests/module/lifecycle/override/figure/test_figure.py) | Added | [1-174](../../../tests/module/lifecycle/override/figure/test_figure.py#L1) | +174 | −0 |
| [`tests/module/lifecycle/override/propose/conftest.py`](../../../tests/module/lifecycle/override/propose/conftest.py) | Added | [1-32](../../../tests/module/lifecycle/override/propose/conftest.py#L1) | +32 | −0 |
| [`tests/module/lifecycle/override/propose/fake/host.py`](../../../tests/module/lifecycle/override/propose/fake/host.py) | Added | [1-48](../../../tests/module/lifecycle/override/propose/fake/host.py#L1) | +48 | −0 |
| [`tests/module/lifecycle/override/propose/helpers.py`](../../../tests/module/lifecycle/override/propose/helpers.py) | Added | [1-182](../../../tests/module/lifecycle/override/propose/helpers.py#L1) | +182 | −0 |
| [`tests/module/lifecycle/override/propose/test_company.py`](../../../tests/module/lifecycle/override/propose/test_company.py) | Added | [1-84](../../../tests/module/lifecycle/override/propose/test_company.py#L1) | +84 | −0 |
| [`tests/module/lifecycle/override/propose/test_engine.py`](../../../tests/module/lifecycle/override/propose/test_engine.py) | Added | [1-54](../../../tests/module/lifecycle/override/propose/test_engine.py#L1) | +54 | −0 |
| [`tests/module/lifecycle/override/propose/test_project.py`](../../../tests/module/lifecycle/override/propose/test_project.py) | Added | [1-172](../../../tests/module/lifecycle/override/propose/test_project.py#L1) | +172 | −0 |
| [`tests/module/lifecycle/override/propose/test_refusal.py`](../../../tests/module/lifecycle/override/propose/test_refusal.py) | Added | [1-105](../../../tests/module/lifecycle/override/propose/test_refusal.py#L1) | +105 | −0 |
| [`tests/module/lifecycle/override/publish/stand_in_host.py`](../../../tests/module/lifecycle/override/publish/stand_in_host.py) | Added | [1-57](../../../tests/module/lifecycle/override/publish/stand_in_host.py#L1) | +57 | −0 |
| [`tests/module/lifecycle/override/publish/test_publish.py`](../../../tests/module/lifecycle/override/publish/test_publish.py) | Added | [1-199](../../../tests/module/lifecycle/override/publish/test_publish.py#L1) | +199 | −0 |
| [`tests/module/lifecycle/override/source/test_source.py`](../../../tests/module/lifecycle/override/source/test_source.py) | Added | [1-176](../../../tests/module/lifecycle/override/source/test_source.py#L1) | +176 | −0 |
| [`tests/module/lifecycle/override/view/test_view.py`](../../../tests/module/lifecycle/override/view/test_view.py) | Added | [1-135](../../../tests/module/lifecycle/override/view/test_view.py#L1) | +135 | −0 |
| **53 files** | | | **+4875** | **−0** |
<!-- /changes -->

- [`src/hscaffold/command/lifecycle/override/override.py`](../../../src/hscaffold/command/lifecycle/override/override.py): the thin command class with its `override` group and `propose` command, lines [`src/hscaffold/command/lifecycle/override/override.py:61-91`](../../../src/hscaffold/command/lifecycle/override/override.py#L61-L91).
- [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py), [`src/hscaffold/model/module/lifecycle/override/figure/figure.py`](../../../src/hscaffold/model/module/lifecycle/override/figure/figure.py), [`src/hscaffold/model/module/lifecycle/override/side/side.py`](../../../src/hscaffold/model/module/lifecycle/override/side/side.py) and [`src/hscaffold/model/module/lifecycle/override/enums.py`](../../../src/hscaffold/model/module/lifecycle/override/enums.py): the frozen models and the level enum, each model with its exceptions. The level rule of the proposal is at [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py:287-307`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py#L287-L307); two sides may not share a ticket, [`src/hscaffold/model/module/lifecycle/override/figure/figure.py:74`](../../../src/hscaffold/model/module/lifecycle/override/figure/figure.py#L74).
- [`src/hscaffold/module/lifecycle/override/source/source.py`](../../../src/hscaffold/module/lifecycle/override/source/source.py) and [`src/hscaffold/module/lifecycle/override/check/check.py`](../../../src/hscaffold/module/lifecycle/override/check/check.py): reading, mapping and the target-level checks.
- [`src/hscaffold/module/lifecycle/override/exception/propose_errors.py`](../../../src/hscaffold/module/lifecycle/override/exception/propose_errors.py): `SEProposeError` and its seven subclasses.
- [`src/hscaffold/module/lifecycle/override/figure/figure.py`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py): the figures from the step records.
- [`src/hscaffold/module/lifecycle/override/view/view.py`](../../../src/hscaffold/module/lifecycle/override/view/view.py) and [`src/hscaffold/module/lifecycle/override/publish/publish.py`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py): the preview, the pull request description and the publication.
- [`src/hscaffold/module/lifecycle/override/propose/propose.py`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py): the flow that ties them together.
- [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md), lines [`src/hscaffold/module/lifecycle/README.md:574-636`](../../../src/hscaffold/module/lifecycle/README.md#L574-L636), and [`src/hscaffold/model/module/lifecycle/README.md`](../../../src/hscaffold/model/module/lifecycle/README.md), lines [`src/hscaffold/model/module/lifecycle/README.md:467-514`](../../../src/hscaffold/model/module/lifecycle/README.md#L467-L514): the override proposal section of each, plus the tree entries.
- The tests mirror the source. The stand-in hosts are [`tests/module/lifecycle/override/publish/stand_in_host.py:18`](../../../tests/module/lifecycle/override/publish/stand_in_host.py#L18) and [`tests/module/lifecycle/override/propose/fake/host.py:18`](../../../tests/module/lifecycle/override/propose/fake/host.py#L18); the end-to-end set-up is [`tests/module/lifecycle/override/propose/helpers.py`](../../../tests/module/lifecycle/override/propose/helpers.py).

## 🧪 How to test it

The command is not registered in the installed `hscaffold` yet, so it is tested through its tests. The tests that use a signed company source need `ssh-keygen`.

```bash
uv run pytest tests/model/module/lifecycle/override tests/module/lifecycle/override -n 2
uv run pytest tests/command/lifecycle/override -n 2
uv run pytest tests/convention tests/layout -n 2
```

The first runs the models, the source, checks, figures, view, publication and the acceptance criteria on a stand-in host with real Git. The second runs the command on its own Typer application. The third runs the conventions.

## 🧾 Evidence

The last run checked a selection (the files changed or failed since the full run of 00:17:42), as [verdict.json](tests-evidences/verdict.json) records.

- [Onto develop](tests-evidences/onto-develop.txt): passed.
- [Ruff format](tests-evidences/ruff-format.txt): passed.
- [Ruff check](tests-evidences/ruff-check.txt): passed.
- [Mypy](tests-evidences/mypy.txt): passed.
- [Pytest](tests-evidences/pytest.txt): 3248 passed, 1 skipped (`tests/convention`, `tests/layout`, `tests/module/lifecycle`).
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- The structure check with open tickets was skipped: "no other ticket is open".

## 🧐 Assumptions accepted

- A control override in three-way mode is refused like a replace one. This is the conservative reading of BR-F3-11: a three-way merge can drop lines of the control.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py), [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | The approved plan leaves out the `override` group's registration in the root application and its skill, because T9.37 held those files. T9.37 is now merged into develop (05757eaf1), so `hscaffold override propose` still cannot be reached from the installed command and has no skill. Add both through an approved plan change or a follow-up ticket. |
| [`src/hscaffold/module/lifecycle/override/check/check.py`](../../../src/hscaffold/module/lifecycle/override/check/check.py), [`src/hscaffold/module/lifecycle/override/propose/propose.py`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py) | `check_locked` passes the override's slash path to `CompanyConfig.is_locked`, which matches dotted key paths. E4 is reached only by coincidence (`rules.yaml` starts with `rules.`), and a personal agent brief, the only file that maps to the project, can never match. Decide how a locked shared key maps to an override path (for example by its first segment) and test it on a real mapping. |
| [`src/hscaffold/module/lifecycle/override/propose/propose.py`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py) | For `--to company` with the default adapter, `git.repository` comes from the company URL's path, on the project's host kind and site. Nothing tests this, and a company on another host would fail only once the push has run. Test it, or record it as a question in `docs/specs/07-questions/`. |
| [`src/hscaffold/module/lifecycle/override/check/check.py`](../../../src/hscaffold/module/lifecycle/override/check/check.py) | `OverrideCheck` builds `OverrideFolder(Path())` with the default comment styles only. A language pack that declares another style for a suffix would change the header that generation expects. Build the folder with the target level's styles once they are known. |
| [`src/hscaffold/module/lifecycle/override/figure/figure.py`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py) | `side()` calls `PhaseFactsReader.ticket` once per ticket, and each call reads the whole call journal again (decision K09), so the cost grows with tickets times records. Read the journal once and reuse its records when the reader allows it. |
| [`docs/tickets/T9.52/PLAN.md`](PLAN.md) | `OverrideView.TITLE` was implemented as `hscaffold override propose`, with the theme's `override` icon in front of it, where the plan pinned the icon inside the title. The decision is sound, since the theme owns the icons and the guard tests forbid emoji outside `core/terminal`. It is recorded in IMPLEMENTATION.md as a deviation from the pinned value. |
| [`docs/tickets/T9.52/PLAN.md`](PLAN.md) | The K02/K08 interface comment of `check_controls` still says "does not start with OverrideFolder.HEADER_TEXT". The code now accepts a control override only when `OverrideFolder.parse` reads it in extend mode. Ask the person to approve the change to "is in extend mode as OverrideFolder.parse reads it", and mark the K02/K08 assumption about the bare header as rejected in PROGRESS.md and IMPLEMENTATION.md. |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Under "The steps run in this order", step 1 and the Mermaid edge B to E place the `SEProposePathError` check before the figures. In the code, `target_path` runs after the figures and after `check_locked`. What each class does is correct; only the order is off. Move the path sentence into step 3, or say the path is checked once the locked keys are. |
| [`src/hscaffold/module/lifecycle/override/check/check.py`](../../../src/hscaffold/module/lifecycle/override/check/check.py) | `mode != OverrideMode.EXTEND` also refuses a three-way override on a control. This is the conservative reading of BR-F3-11 and is accepted. It is recorded as a decision in IMPLEMENTATION.md so that a later ticket does not loosen it by mistake. |
