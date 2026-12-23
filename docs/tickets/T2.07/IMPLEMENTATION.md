# 🎫 T2.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The generation follows the step order of UC-F1-07 and the toolchain `harness.yaml` selects (REQ-T02-05, D39), as [TICKET.md](TICKET.md) states.
- The `runnable-lifecycle` convention: a class whose `run` is a lifecycle method subclasses `Runnable`, and `run` returns nothing ([`AGENT.md`](../../../AGENT.md)).
- No module-level code, no nested function, no logic in `commands/`, one class per file, and every multi-statement function logs ([`AGENT.md`](../../../AGENT.md)).
- A step is `done` only after its files are written, and nothing is written when one file is refused (UC-F1-07, [TICKET.md](TICKET.md)).
- A pack never imports another pack or adapter ([`AGENT.md`](../../../AGENT.md)), and a worker never works around a file it does not own (TKT-19).
- A rerun does nothing twice (REQ-T01-03, BR-F1-05).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Name of the entry point | `generate() -> ExitCode` | `SetupGeneration` as a `Runnable` | Not a Runnable, so no lifecycle |
| [📜 D2](#d2) | Files of a skeleton step in the plan | `SetupPlan._pack_files` mirrors the render | One shared `PackSet` method | Two copies that can drift |
| [📜 D3](#d3) | Reaching the toolchain's skeleton | `getattr` on `toolchain_skeleton` | Declare it in `LanguagePack` | Interface does not state it |
| [📜 D4](#d4) | All-or-nothing write | Check the batch first, roll back created paths | Check each file before its write | A second manifest read |
| [📜 D5](#d5) | Failure handling in `perform` | Catch `SEException` only, re-raise | Catch `Exception` | An unexpected error leaves a step `running` |
| [📜 D6](#d6) | Shape of `perform` | Private helpers with the dispatch in `_dispatch` | One long method | More small methods |
| [📜 D7](#d7) | Building the plan's rows | Rows with a placeholder order, numbered in one loop | A running counter | Placeholder `order` |
| [📜 D8](#d8) | Packs from the registry | Check type and subclass before use | Trust the registry contract | A little redundancy |
| [📜 D9](#d9) | Git failures | One exception, two paths | A separate class for a missing Git | Causes differ only in the message |
| [📜 D10](#d10) | Done screen layout | Numbered lines, table for files | A table for the next steps | A badge on every line |
| [📜 D11](#d11) | Key files of the done screen | Public `Toolset.adapters(...)` | Private `Toolset._load` | Adapters loaded once per entry |
| [📜 D12](#d12) | Render helpers | Private `_merge` and `_adapter_known` in the render | Reuse `ScopeRender` | About 20 duplicated lines |
| [📜 D13](#d13) | Test stack | Real packs and adapter, YAML through the real loader | Fakes | Tests depend on shipped templates |

## <a id="d1"></a>📜 D1: Name of the entry point

**Chosen:** `generate() -> ExitCode` · **Where:** [`generation.py:124`](../../../src/hscaffold/modules/setup/generations/generation.py#L124) · **Source:** K19, then fix of the review (round 1)

| Option | For | Against |
| --- | --- | --- |
| ✅ Rename `run` to `generate` | Smallest change. Same pattern as `Doctor.diagnose()` and `SetupWizard.init()`. The convention stays enforced in full. | `SetupGeneration` has no lifecycle. |
| `SetupGeneration` subclasses `Runnable` | Follows the lifecycle of the rule. | `run()` returns `None` there, but the pinned interface needs an `ExitCode` (K19). Results would become attributes. |
| Relax the `runnable-lifecycle` scanner (first K19 attempt) | Keeps `run`. | A value-returning `run` anywhere else would also escape the rule. Reverted after the review. |

**Trade-off:** the plan's interface said `run()`, so it is out of date: callers use `generate()`.

**Revisit when:** a ticket gives the engine's commands a shared lifecycle. T2.08 and T2.13 call `generate()` from the init command.

## <a id="d2"></a>📜 D2: Files of a skeleton step in the plan

**Chosen:** a private `_pack_files` in the plan · **Where:** [`plan.py:74`](../../../src/hscaffold/modules/setup/plans/plan.py#L74) · **Source:** fix of the review, round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy the render's selection (entries, then `toolchain_skeleton` when a toolchain is set) | Fits the worker's files. The plan lists what `StepRender` writes for `npm` or `jest` (E-F1-02, S-F1-04, REQ-T02-05, D39). | Two copies that can drift apart. |
| One `PackSet` helper used by plan and render | One place. | `pack_set.py` and `render.py` belong to other tasks, so it could not be done in the fix. |
| `PackSet.toolchain` then `toolchain_skeleton` for every pack | Reuses existing code. | `toolchain` returns the first declared toolchain for a bare id, which forces `toolchain_skeleton` on packs that have none, such as Python. |

**Trade-off:** a duplication accepted to close a blocking defect.

**Revisit when:** first follow-up of [EXPLAIN.md](EXPLAIN.md): add `PackSet.skeleton_files(config, pack)`.

## <a id="d3"></a>📜 D3: Reaching the toolchain's skeleton

**Chosen:** `getattr` duck typing · **Where:** [`render.py:87`](../../../src/hscaffold/modules/setup/renders/render.py#L87) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `getattr(pack, "toolchain_skeleton")`, else `skeleton()` | Stays in the task's files. Imports no pack. | The interface does not state the optional method. |
| Add `toolchain_skeleton` to `LanguagePack` | Explicit. | Touches files of a pack ticket. |
| Import `PythonPack` by name | Direct. | Forbidden by the layout rule. |
| `skeleton()` reads the toolchain from the config | One call. | Belongs to the pack's own task. |

**Trade-off:** an unstated optional method.

**Revisit when:** the pack interface is next changed.

## <a id="d4"></a>📜 D4: All-or-nothing write

**Chosen:** check the unmanaged files of the whole batch, record the folders created one by one, remove with `rmdir` · **Where:** [`writer.py:113`](../../../src/hscaffold/modules/setup/writers/writer.py#L113) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Batch check, `_missing_parents` plus `mkdir()`, rollback of created files then folders in reverse | Nothing is written when one file is refused, as UC-F1-07 requires. Rollback removes only what this call created. | A little more code and a second manifest read. |
| Check each file before its write | Fewer reads. | Earlier files are already written when a later one is refused. |
| `mkdir(parents=True)` and diff the tree, or `shutil.rmtree` | Shorter. | Cannot tell what this call created. `rmtree` could delete content it did not create. |
| Folder creation in `AtomicWrite` | One owner. | Not stated by K13 as an option it could use. |

**Trade-off:** more code for a rollback that never deletes foreign content.

**Revisit when:** the atomic write itself creates parents.

## <a id="d5"></a>📜 D5: Failure handling in `perform`

**Chosen:** catch `SEException`, end the bar failed with the cause, log at ERROR, bare `raise` · **Where:** [`performer.py:172`](../../../src/hscaffold/modules/setup/performers/performer.py#L172) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `except SEException` | AGENT.md says to catch specific types. `KeyboardInterrupt` passes through. | An unexpected error leaves the step `running` for the next run, as does the `StopIteration` in the follow-ups. |
| `except Exception` | Every failure is recorded. | A broad catch, allowed only where any failure must be reported. |
| Wrap in a new exception | A uniform type. | Loses the original type. |

**Trade-off:** the resume covers an interrupted step, but not a bug.

**Revisit when:** the `next(...)` follow-up is fixed with an `SE` error.

## <a id="d6"></a>📜 D6: Shape of `perform`

**Chosen:** private `_dispatch`, `_skeleton`, `_harness`, `_verify`, `_on_file` · **Where:** [`performer.py:96-171`](../../../src/hscaffold/modules/setup/performers/performer.py#L96-L171) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helpers | `perform` keeps only the try/except and bookkeeping. `on_file` is a bound method. | More methods. |
| One long method | One place. | Hard to read. |
| Nested `on_file` | Closes over the bar. | Nested functions are forbidden. |

**Trade-off:** more small methods, each with its docstring.

**Revisit when:** a step kind is added.

## <a id="d7"></a>📜 D7: Building the plan's rows

**Chosen:** rows with `order` 0, numbered in one loop and validated with `SetupStep.model_validate` · **Where:** [`plan.py:152`](../../../src/hscaffold/modules/setup/plans/plan.py#L152) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Placeholder then loop | Helpers ignore numbering. The frozen model is built once. | A placeholder value. |
| A running counter given to each helper | No placeholder. | Every helper takes the counter. |
| Build, then `model_copy` | Immutable steps. | Builds each model twice. |

Module switches are read with `getattr(config.modules, name)` over `MODULE_NAMES`: short and one constant for the order, but the field names must equal the constant.

**Trade-off:** coupling to field names.

**Revisit when:** modules stop being flat fields.

## <a id="d8"></a>📜 D8: Packs from the registry

**Chosen:** check `isinstance(type)` and `issubclass(LanguagePack)` before instantiating · **Where:** [`pack_set.py:56`](../../../src/hscaffold/modules/setup/pack_sets/pack_set.py#L56) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Check in `PackSet` | Gives the specified `SEPackSetPackInvalid`. Narrows the type for mypy. | Redundant with the registry's verifier. |
| Trust the registry contract verifier | Less code. | No specified error, and no narrowing. |

**Trade-off:** a small redundancy.

**Revisit when:** the registry returns typed classes.

## <a id="d9"></a>📜 D9: Git failures

**Chosen:** `SERepositoryInitGitFailed` for both paths, cause chained only for the `OSError` path, first non-empty stderr line quoted · **Where:** [`repository_init.py:59`](../../../src/hscaffold/modules/setup/repositories/repository_init.py#L59) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One exception, one `ACTION` | Follows the interface. | The two causes differ only in the message. |
| A class for a missing Git | Separate handling. | No caller handles them apart. |
| One `except` for both | Shorter. | A non-zero exit has no exception to chain. |
| Quote all of stderr or stdout | More detail. | The message stays one short line with the first line only. |

**Trade-off:** further Git detail is dropped.

**Revisit when:** a caller needs to tell the cases apart.

## <a id="d10"></a>📜 D10: Done screen layout

**Chosen:** numbered lines with `console.write`, a table for files, typed lines for skipped steps and problems · **Where:** [`completion_screen.py:97`](../../../src/hscaffold/modules/setup/completions/completion_screen.py#L97) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Lines for next steps | A table would split the number from a plain `name: value` line, and steps without a purpose would have an empty cell. | No table alignment. |
| `console.table` for next steps | Aligned. | The issue above. |
| Plain lines for every block | Simple. | No icon or colour (REQ-T09-07). |

**Trade-off:** a kind on every line.

**Revisit when:** the console gets a numbered list.

## <a id="d11"></a>📜 D11: Key files of the done screen

**Chosen:** `toolset.adapters(config, scope, None)` by ID · **Where:** [`generation.py:104`](../../../src/hscaffold/modules/setup/generations/generation.py#L104) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Public API | Stable. | Loads each scope's adapters once per entry. |
| Private `Toolset._load` | One load. | Calls a private method. |

**Trade-off:** repeated loads, which are cheap.

**Revisit when:** `Toolset` exposes one adapter by ID.

## <a id="d12"></a>📜 D12: Render helpers

**Chosen:** a private `_merge` and an `_adapter_known` that repeats the template lookup · **Where:** [`render.py:58`](../../../src/hscaffold/modules/setup/renders/render.py#L58) and [`render.py:109`](../../../src/hscaffold/modules/setup/renders/render.py#L109) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own helpers | Touches no file outside the brief. The bytes equal `ScopeRender`'s. | About 20 duplicated lines. |
| Reuse `ScopeRender` | No duplication. | Needs changes outside the brief. |
| A shared class | One place. | Same, and a new file. |

**Trade-off:** duplicated lookup.

**Revisit when:** `ScopeRender` is next changed.

## <a id="d13"></a>📜 D13: Test stack

**Chosen:** the real `Toolset`, claude-code adapter and `PythonPack`, `harness.yaml` read through `HarnessConfigFile`, a fake pack only for error flows · **Where:** [`test_render.py`](../../../tests/setup/renders/test_render.py), [`test_verification.py`](../../../tests/setup/verifications/test_verification.py), [`helpers.py`](../../../tests/e2e/generations/helpers.py) · **Source:** K01, K02, K05, K06, K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Real parts | Test what ships and the real templates. The expected files come from the pack, not from hard-coded lists. | Tests depend on those classes and templates. |
| A fixed toolset with an echo adapter, as in tests/lifecycle | Isolated. | Does not test the templates. |
| Build `HarnessConfig` directly | Shorter. | Skips the validation path. |

Other test choices: each test file defines its own helpers rather than importing another folder's (K05, TKT-19); rich mode is faked by patching `isatty` as the terminal tests do (K08); a POSIX script is the failing Git, skipped on Windows (K04); criteria 6 and 7 share one failing set-up, an unmanaged [`CLAUDE.md`](../../../CLAUDE.md) (K10). The tests of criterion 3 skip without `pnpm`, which the follow-ups raise.

**Trade-off:** a template change can break these tests.

**Revisit when:** the adapters' templates change often.

## 🧐 Assumptions behind the choices

None.
