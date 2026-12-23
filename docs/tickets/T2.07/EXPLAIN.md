# 🎫 T2.07: Generation of the skeleton and the harness with progress bars

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Generates a project from its `harness.yaml`: the Git repository, each language's skeleton, the modules, each AI tool's harness files, the CI step and a final verification.
- Shows one progress bar per step in a terminal and plain one-line events without a terminal or with `NO_COLOR`.
- Writes each file through a temporary name, lists it with its hash in the manifest of its scope, and refuses a file that exists, holds other bytes and is not managed.
- Records a step as done only after its files are written, failed with its cause on an error, and skipped with its reason for an adapter not built yet.
- Ends on a done screen with the files written, the skipped steps, any problem and the next steps.

## 🏗️ How it works

1. **Entry point:** `SetupGeneration.generate()` loads `harness.yaml`, plans the steps, runs them and shows the done screen, in [`generation.py:124`](../../../src/hscaffold/modules/setup/generations/generation.py#L124). It returns an exit code.
2. **Packs and toolchains:** `PackSet` turns the `languages` entries into packs, their toolchain and their folders, in [`pack_set.py:37`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py#L37) (`entries`), [`pack_set.py:56`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py#L56) (`packs`), [`pack_set.py:103`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py#L103) (`toolchain`) and [`pack_set.py:121`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py#L121) (`folders`).
3. **The plan:** `SetupPlan.steps()` builds the pending steps in the order of UC-F1-07 (`git-init`, skeletons, modules, harness per tool and scope, `ci:<host>`, `verify`) and numbers them from 1, in [`plan.py:152`](../../../src/hscaffold/modules/setup/plans/plan.py#L152). The files of a skeleton step come from [`plan.py:74`](../../../src/hscaffold/modules/setup/plans/plan.py#L74), which follows the chosen toolchain.
4. **One step:** `StepPerformer.perform()` starts the bar, dispatches the step, then ends it done, skipped or failed, in [`performer.py:172`](../../../src/hscaffold/modules/setup/performers/performer.py#L172). It catches only `SEException`, ends the bar as failed with the cause and re-raises.
5. **Git:** `RepositoryInit.initialise()` skips a folder that is already a repository, otherwise runs `git init` and raises `SERepositoryInitGitFailed` on a missing Git or a non-zero exit, in [`repository_init.py:59`](../../../src/hscaffold/modules/setup/repositories/repository_init.py#L59).
6. **Rendering:** `StepRender.skeleton()` and `StepRender.harness()` render the pack's and the adapter's templates with the answers and merge the overrides, in [`render.py:150`](../../../src/hscaffold/modules/setup/renders/render.py#L150) and [`render.py:176`](../../../src/hscaffold/modules/setup/renders/render.py#L176). The toolchain's skeleton is picked in [`render.py:87`](../../../src/hscaffold/modules/setup/renders/render.py#L87).
7. **Writing:** `StepWriter.write()` first checks the whole batch for unmanaged files, then writes each file, creates only the missing folders it records, rolls back what it created on a failure, and returns the manifest, in [`writer.py:113`](../../../src/hscaffold/modules/setup/writers/writer.py#L113).
8. **Verification:** `SetupVerification.verify()` runs the doctor, `problems()` lists its failed checks and `check()` raises when any is left, in [`verification.py:54`](../../../src/hscaffold/modules/setup/verifications/verification.py#L54), [`verification.py:65`](../../../src/hscaffold/modules/setup/verifications/verification.py#L65) and [`verification.py:83`](../../../src/hscaffold/modules/setup/verifications/verification.py#L83).
9. **Done screen:** `CompletionScreen.show()` prints the result line, files, skipped steps, problems and numbered next steps, in [`completion_screen.py:97`](../../../src/hscaffold/modules/setup/completions/completion_screen.py#L97). A verification failure still reaches it: `generate()` turns it into a failure exit code.

```mermaid
flowchart LR
    G[SetupGeneration.generate] --> P[SetupPlan.steps]
    G --> S[StepPerformer.perform per step]
    S --> R[RepositoryInit]
    S --> N[StepRender]
    N --> W[StepWriter]
    S --> V[SetupVerification]
    G --> C[CompletionScreen.show]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Modified | [27-28](../../../src/hscaffold/modules/setup/README.md#L27), [69-72](../../../src/hscaffold/modules/setup/README.md#L69), [96-106](../../../src/hscaffold/modules/setup/README.md#L96), [201-289](../../../src/hscaffold/modules/setup/README.md#L201), [343-344](../../../src/hscaffold/modules/setup/README.md#L343), [399-400](../../../src/hscaffold/modules/setup/README.md#L399), [431-438](../../../src/hscaffold/modules/setup/README.md#L431), [459](../../../src/hscaffold/modules/setup/README.md#L459), [467](../../../src/hscaffold/modules/setup/README.md#L467), [472-473](../../../src/hscaffold/modules/setup/README.md#L472) | +122 | −7 |
| [`src/hscaffold/modules/setup/completions/__init__.py`](../../../src/hscaffold/modules/setup/completions/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/completions/completion_screen.py`](../../../src/hscaffold/modules/setup/completions/completion_screen.py) | Added | [1-147](../../../src/hscaffold/modules/setup/completions/completion_screen.py#L1) | +147 | −0 |
| [`src/hscaffold/modules/setup/generations/__init__.py`](../../../src/hscaffold/modules/setup/generations/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/generations/generation.py`](../../../src/hscaffold/modules/setup/generations/generation.py) | Added | [1-165](../../../src/hscaffold/modules/setup/generations/generation.py#L1) | +165 | −0 |
| [`src/hscaffold/modules/setup/pack_sets/__init__.py`](../../../src/hscaffold/modules/setup/pack_sets/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/pack_sets/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/pack_sets/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/modules/setup/pack_sets/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/modules/setup/pack_sets/exceptions/pack_set_errors.py`](../../../src/hscaffold/modules/setup/pack_sets/exceptions/pack_set_errors.py) | Added | [1-38](../../../src/hscaffold/modules/setup/pack_sets/exceptions/pack_set_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/modules/setup/pack_sets/pack_set.py`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py) | Added | [1-136](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py#L1) | +136 | −0 |
| [`src/hscaffold/modules/setup/performers/__init__.py`](../../../src/hscaffold/modules/setup/performers/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/performers/performer.py`](../../../src/hscaffold/modules/setup/performers/performer.py) | Added | [1-199](../../../src/hscaffold/modules/setup/performers/performer.py#L1) | +199 | −0 |
| [`src/hscaffold/modules/setup/plans/__init__.py`](../../../src/hscaffold/modules/setup/plans/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/plans/plan.py`](../../../src/hscaffold/modules/setup/plans/plan.py) | Added | [1-173](../../../src/hscaffold/modules/setup/plans/plan.py#L1) | +173 | −0 |
| [`src/hscaffold/modules/setup/renders/__init__.py`](../../../src/hscaffold/modules/setup/renders/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/renders/render.py`](../../../src/hscaffold/modules/setup/renders/render.py) | Added | [1-198](../../../src/hscaffold/modules/setup/renders/render.py#L1) | +198 | −0 |
| [`src/hscaffold/modules/setup/repositories/__init__.py`](../../../src/hscaffold/modules/setup/repositories/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/repositories/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/repositories/exceptions/__init__.py) | Added | [1-11](../../../src/hscaffold/modules/setup/repositories/exceptions/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/modules/setup/repositories/exceptions/repository_init_errors.py`](../../../src/hscaffold/modules/setup/repositories/exceptions/repository_init_errors.py) | Added | [1-28](../../../src/hscaffold/modules/setup/repositories/exceptions/repository_init_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/modules/setup/repositories/repository_init.py`](../../../src/hscaffold/modules/setup/repositories/repository_init.py) | Added | [1-100](../../../src/hscaffold/modules/setup/repositories/repository_init.py#L1) | +100 | −0 |
| [`src/hscaffold/modules/setup/verifications/__init__.py`](../../../src/hscaffold/modules/setup/verifications/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/verifications/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/verifications/exceptions/__init__.py) | Added | [1-11](../../../src/hscaffold/modules/setup/verifications/exceptions/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/modules/setup/verifications/exceptions/setup_verification_errors.py`](../../../src/hscaffold/modules/setup/verifications/exceptions/setup_verification_errors.py) | Added | [1-28](../../../src/hscaffold/modules/setup/verifications/exceptions/setup_verification_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/modules/setup/verifications/verification.py`](../../../src/hscaffold/modules/setup/verifications/verification.py) | Added | [1-101](../../../src/hscaffold/modules/setup/verifications/verification.py#L1) | +101 | −0 |
| [`src/hscaffold/modules/setup/writers/__init__.py`](../../../src/hscaffold/modules/setup/writers/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/writers/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/writers/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/modules/setup/writers/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/modules/setup/writers/exceptions/step_writer_errors.py`](../../../src/hscaffold/modules/setup/writers/exceptions/step_writer_errors.py) | Added | [1-38](../../../src/hscaffold/modules/setup/writers/exceptions/step_writer_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/modules/setup/writers/writer.py`](../../../src/hscaffold/modules/setup/writers/writer.py) | Added | [1-165](../../../src/hscaffold/modules/setup/writers/writer.py#L1) | +165 | −0 |
| [`tests/e2e/.graphify/GRAPH_REPORT.md`](../../../tests/e2e/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +64 | −0 |
| [`tests/e2e/.graphify/graph.svg`](../../../tests/e2e/.graphify/graph.svg) | Added | 🔄 generated | +1966 | −0 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [1-3](../../../tests/e2e/README.md#L1), [5-8](../../../tests/e2e/README.md#L5), [10-161](../../../tests/e2e/README.md#L10) | +159 | −3 |
| [`tests/e2e/generations/helpers.py`](../../../tests/e2e/generations/helpers.py) | Added | [1-128](../../../tests/e2e/generations/helpers.py#L1) | +128 | −0 |
| [`tests/e2e/generations/test_outcomes.py`](../../../tests/e2e/generations/test_outcomes.py) | Added | [1-114](../../../tests/e2e/generations/test_outcomes.py#L1) | +114 | −0 |
| [`tests/e2e/generations/test_toolchains.py`](../../../tests/e2e/generations/test_toolchains.py) | Added | [1-94](../../../tests/e2e/generations/test_toolchains.py#L1) | +94 | −0 |
| [`tests/setup/completions/test_completion_screen.py`](../../../tests/setup/completions/test_completion_screen.py) | Added | [1-131](../../../tests/setup/completions/test_completion_screen.py#L1) | +131 | −0 |
| [`tests/setup/generations/test_generation.py`](../../../tests/setup/generations/test_generation.py) | Added | [1-152](../../../tests/setup/generations/test_generation.py#L1) | +152 | −0 |
| [`tests/setup/pack_sets/test_pack_set.py`](../../../tests/setup/pack_sets/test_pack_set.py) | Added | [1-82](../../../tests/setup/pack_sets/test_pack_set.py#L1) | +82 | −0 |
| [`tests/setup/performers/test_performer.py`](../../../tests/setup/performers/test_performer.py) | Added | [1-145](../../../tests/setup/performers/test_performer.py#L1) | +145 | −0 |
| [`tests/setup/plans/test_plan.py`](../../../tests/setup/plans/test_plan.py) | Added | [1-130](../../../tests/setup/plans/test_plan.py#L1) | +130 | −0 |
| [`tests/setup/renders/fake_pack.py`](../../../tests/setup/renders/fake_pack.py) | Added | [1-71](../../../tests/setup/renders/fake_pack.py#L1) | +71 | −0 |
| [`tests/setup/renders/templates/fake-missing-value.md.tpl`](../../../tests/setup/renders/templates/fake-missing-value.md.tpl) | Added | [1](../../../tests/setup/renders/templates/fake-missing-value.md.tpl#L1) | +1 | −0 |
| [`tests/setup/renders/templates/fake-readme.md.tpl`](../../../tests/setup/renders/templates/fake-readme.md.tpl) | Added | [1](../../../tests/setup/renders/templates/fake-readme.md.tpl#L1) | +1 | −0 |
| [`tests/setup/renders/test_render.py`](../../../tests/setup/renders/test_render.py) | Added | [1-110](../../../tests/setup/renders/test_render.py#L1) | +110 | −0 |
| [`tests/setup/repositories/test_repository_init.py`](../../../tests/setup/repositories/test_repository_init.py) | Added | [1-76](../../../tests/setup/repositories/test_repository_init.py#L1) | +76 | −0 |
| [`tests/setup/verifications/test_verification.py`](../../../tests/setup/verifications/test_verification.py) | Added | [1-135](../../../tests/setup/verifications/test_verification.py#L1) | +135 | −0 |
| [`tests/setup/writers/test_writer.py`](../../../tests/setup/writers/test_writer.py) | Added | [1-116](../../../tests/setup/writers/test_writer.py#L1) | +116 | −0 |
| **45 files** | | | **+5361** | **−10** |
<!-- /changes -->

- [`src/hscaffold/modules/setup/generations/generation.py`](../../../src/hscaffold/modules/setup/generations/generation.py), lines [`124-165`](../../../src/hscaffold/modules/setup/generations/generation.py#L124-L165): the entry point `generate()`, `next_commands()` and `key_files()` for the done screen.
- [`src/hscaffold/modules/setup/plans/plan.py`](../../../src/hscaffold/modules/setup/plans/plan.py), lines [`74-93`](../../../src/hscaffold/modules/setup/plans/plan.py#L74-L93) and [`152-173`](../../../src/hscaffold/modules/setup/plans/plan.py#L152-L173): the pack's files for the chosen toolchain and the numbered steps.
- [`src/hscaffold/modules/setup/performers/performer.py`](../../../src/hscaffold/modules/setup/performers/performer.py), lines [`96-171`](../../../src/hscaffold/modules/setup/performers/performer.py#L96-L171) (step dispatch) and [`172-199`](../../../src/hscaffold/modules/setup/performers/performer.py#L172-L199) (`perform`): runs a step with its bar and state.
- [`src/hscaffold/modules/setup/renders/render.py`](../../../src/hscaffold/modules/setup/renders/render.py) and its [test templates](../../../tests/setup/renders/fake_pack.py): rendering with merged overrides.
- [`src/hscaffold/modules/setup/writers/writer.py`](../../../src/hscaffold/modules/setup/writers/writer.py), lines [`113-165`](../../../src/hscaffold/modules/setup/writers/writer.py#L113-L165), with its [exceptions](../../../src/hscaffold/modules/setup/writers/exceptions/step_writer_errors.py): the all-or-nothing write.
- [`src/hscaffold/modules/setup/repositories/repository_init.py`](../../../src/hscaffold/modules/setup/repositories/repository_init.py), lines [`59-100`](../../../src/hscaffold/modules/setup/repositories/repository_init.py#L59-L100), with its [exceptions](../../../src/hscaffold/modules/setup/repositories/exceptions/repository_init_errors.py): `git init`.
- [`src/hscaffold/modules/setup/verifications/verification.py`](../../../src/hscaffold/modules/setup/verifications/verification.py) and its [exceptions](../../../src/hscaffold/modules/setup/verifications/exceptions/setup_verification_errors.py): the last step.
- [`src/hscaffold/modules/setup/pack_sets/pack_set.py`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py) and its [exceptions](../../../src/hscaffold/modules/setup/pack_sets/exceptions/pack_set_errors.py): packs, toolchains and folders from the configuration.
- [`src/hscaffold/modules/setup/completions/completion_screen.py`](../../../src/hscaffold/modules/setup/completions/completion_screen.py): the done screen.
- The `__init__.py` files of the new folders, such as [`generations/__init__.py`](../../../src/hscaffold/modules/setup/generations/__init__.py).
- [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md), from [line 201](../../../src/hscaffold/modules/setup/README.md#L201): the section "The generation of the project" with a class diagram and the step order.
- [`tests/setup/`](../../../tests/setup/plans/test_plan.py): one test file per class, such as [`test_plan.py`](../../../tests/setup/plans/test_plan.py), [`test_writer.py`](../../../tests/setup/writers/test_writer.py), [`test_performer.py`](../../../tests/setup/performers/test_performer.py), [`test_generation.py`](../../../tests/setup/generations/test_generation.py), [`test_completion_screen.py`](../../../tests/setup/completions/test_completion_screen.py), [`test_pack_set.py`](../../../tests/setup/pack_sets/test_pack_set.py), [`test_render.py`](../../../tests/setup/renders/test_render.py), [`test_repository_init.py`](../../../tests/setup/repositories/test_repository_init.py) and [`test_verification.py`](../../../tests/setup/verifications/test_verification.py).
- [`tests/e2e/generations/`](../../../tests/e2e/generations/helpers.py): the ten acceptance criteria end to end, in [`test_toolchains.py`](../../../tests/e2e/generations/test_toolchains.py) and [`test_outcomes.py`](../../../tests/e2e/generations/test_outcomes.py), with [`helpers.py`](../../../tests/e2e/generations/helpers.py).
- [`tests/e2e/README.md`](../../../tests/e2e/README.md) and its [graph report](../../../tests/e2e/.graphify/GRAPH_REPORT.md): the criteria table and the drawn graph.

## 🧪 How to test it

```bash
uv run pytest tests/setup -n 2
uv run pytest tests/e2e/generations -n 2 -rs
uv run mypy src tests
```

The first checks each class, the second generates real projects and runs their toolchain commands (`-rs` names the skipped tests), the third checks the types.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 6328 passed, 13 skipped.
- [mypy](tests-evidences/mypy.txt): no issues.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Checks onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt), [ticket references](tests-evidences/ticket-refs.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml), [`tests/e2e/generations/test_toolchains.py`](../../../tests/e2e/generations/test_toolchains.py) | The TypeScript e2e test (criterion 3) skips wherever `pnpm` is missing. The CI `checks` job installs Poetry but not pnpm, and the `typescript-pack` job runs only tests/packs/typescript. The evidence shows 13 skipped tests without naming them. Run tests/e2e/generations in a job that has pnpm and Node, or record the skips with `-rs`. |
| [`plan.py`](../../../src/hscaffold/modules/setup/plans/plan.py), [`generation.py`](../../../src/hscaffold/modules/setup/generations/generation.py) | The project-management tool has no step: it shows only on the done screen and is never recorded `skipped` in the setup state. The S-F1-04 mock-up shows it as a step line. The ci step's title reads `CI for github`, but S-F1-04 writes `CI for GitHub`: use the host's display name. |
| [`performer.py`](../../../src/hscaffold/modules/setup/performers/performer.py), [`generation.py`](../../../src/hscaffold/modules/setup/generations/generation.py) | `next(...)` in `_harness` and `key_files` raises a bare StopIteration when no adapter has the tool's id. It escapes the performer's `except SEException` and leaves the step `running`. It cannot happen with today's registry, but an `SE` error would make it a clean failure. |
| [`render.py`](../../../src/hscaffold/modules/setup/renders/render.py), [`language_pack.py`](../../../src/hscaffold/packs/language_pack.py) | `toolchain_skeleton` is reached through `getattr` duck typing, and the toolchain selection repeats `PackSet.toolchain`. Declare `toolchain_skeleton` in the LanguagePack interface (a pack ticket) and select the toolchain in one place. |
| [`README.md`](../../../src/hscaffold/modules/setup/README.md) | The class diagram gives `StepWriter.write(...) List`, but it returns a Manifest. "A step that would write a file the manifest does not list stops" should say "a file that exists, holds other bytes and that the manifest does not list". The redrawn modules/setup/.graphify files are not in T2.07's file list: check that the commit carries a graph drawn from the new classes. |
| [`plan.py`](../../../src/hscaffold/modules/setup/plans/plan.py), [`render.py`](../../../src/hscaffold/modules/setup/renders/render.py), [`pack_set.py`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py), [`test_pack_set.py`](../../../tests/setup/pack_sets/test_pack_set.py) | `SetupPlan._pack_files` ([line 74](../../../src/hscaffold/modules/setup/plans/plan.py#L74)) copies `StepRender._skeleton_files` ([line 87](../../../src/hscaffold/modules/setup/renders/render.py#L87)). They agree today but can drift. Move the choice into one PackSet method, for example `PackSet.skeleton_files(config, pack)` built on `PackSet.toolchain`, call it from both, and test it in test_pack_set.py. |
| [`PLAN.md`](PLAN.md), [`IMPLEMENTATION.md`](IMPLEMENTATION.md) | The approved plan's interface still names `SetupGeneration.run()`. [D1](IMPLEMENTATION.md#d1) records the rename to `generate()`, so that T2.08 and T2.13 wire `generate()` into the init command. |
