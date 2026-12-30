# 🎫 T9.53: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One cap on agents running and started, shared by every session of the machine, and a throttle that never blocks the work by its own failure ([REQ-T06-28](../../specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).
- Heavy checks never wait on themselves and keep their temporary files with their run ([REQ-T06-31](../../specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)).
- A running agent is never stopped ([D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)).
- The configuration of a project that sets none of the new keys stays as it was (D47, as the plan states in [PLAN.md](PLAN.md)).
- A running class is an `AsyncRunnable` built in a factory, and `src/` passes no logger to what it builds ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How to cap starts | A separate `MachineThrottle` with its own keys | The credit check's budget of requests | A second shared state |
| [📜 D2](#d2) | How sessions share state | Files and locks per holder | A base ledger shared with the credit check | Repeated ledger code |
| [📜 D3](#d3) | Different settings on one machine | The stricter value of each | Each repository applies its own | One repository slows the others |
| [📜 D4](#d4) | Throttle failure or long wait | Forced start with a warning | Fail or keep waiting | A cap can be exceeded |
| [📜 D5](#d5) | Who builds the throttle of a run | The factory, one per run | The caller passes one in | No run id, key is the worktree |
| [📜 D6](#d6) | Name of a run's scratch folder | `<task id>-<uuid hex>` | One folder per worktree | Long names |
| [📜 D7](#d7) | How `create()` knows what it made | The outcome of `mkdir` | `is_dir()` then `mkdir` | A small helper |
| [📜 D8](#d8) | Making the run's folder | No parents, one retry | `mkdir(parents=True)` | A retry path |
| [📜 D9](#d9) | Removing the shared folder | `os.rmdir`, `ENOTEMPTY` normal | List first, or warn on every failure | An error-code filter |
| [📜 D10](#d10) | Cleaning a tree's scratch folder | `DoneTree` empties it itself | `ScratchFolder.remove()` deletes what it did not make | The tree deletes all of `<tree>.tmp` |
| [📜 D11](#d11) | Telling a child of a held slot | `HSCAFFOLD_HEAVY_SLOT` | Let the child wait for its own slot | The variable is trusted |
| [📜 D12](#d12) | One end-to-end run at a time | A lock taken after a slot | None named | The lock is not inherited |
| [📜 D13](#d13) | No slot at hand-back | Leave the check to the done check | Wait without limit | A check is deferred |
| [📜 D14](#d14) | A report during a hold | Write nothing | Keep the later end | A longer delay is ignored |
| [📜 D15](#d15) | New keys in the dump | Left out while unset | Write the defaults | The defaults are not visible in the file |
| [📜 D16](#d16) | A failing test blocked by another file | Keep it and report the blocker | Weaken the test | A red check until the fix |
| [📜 D17](#d17) | Shared scratch cases | Parametrise over `run` | Separate tests | `run=None` failed on the missing argument first |
| [📜 D18](#d18) | Retry and `OSError` paths | No test | Threads or permission bits | Two paths untested |
| [📜 D19](#d19) | How tests read a run's folder | `run.scratch.path` | Child processes or listing | Tests use an attribute |
| [📜 D20](#d20) | Pre-existing shared folder test | Empty and with a file | With a file only | One more case |
| [📜 D21](#d21) | README of the folders | Shared and run folder | Old one-folder text | A longer section |

## <a id="d1"></a>📜 D1: How to cap the starts of a minute

**Chosen:** a `MachineThrottle` with the `orchestrator.throttle` keys · **Where:** [`src/hscaffold/engine/orchestrator/limit/throttle/throttle.py:28`](../../../src/hscaffold/engine/orchestrator/limit/throttle/throttle.py#L28) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Own throttle | The keys REQ-T06-28 names; caps running agents and starts | A second shared folder beside the credit check's |
| The credit check's budget of requests | The parity test capped starts through it | REQ-T06-28 names other keys |

**Trade-off:** two pieces of shared state, to follow the specified keys.

**Revisit when:** a decision merges the throttle into the credit check.

## <a id="d2"></a>📜 D2: How sessions share the state

**Chosen:** `throttle.lock` around reads and writes, one file and lock per slot and repository · **Where:** [`src/hscaffold/engine/orchestrator/limit/throttle/ledger/ledger.py:154-176`](../../../src/hscaffold/engine/orchestrator/limit/throttle/ledger/ledger.py#L154-L176) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ A ledger of its own | A dead holder's lock is free, so its slot is dropped | Repeats the credit ledger's lock, atomic write and probing |
| A base ledger shared with the credit check | The same logic written once, as [`AGENT.md`](../../../AGENT.md) asks | Was not done in this ticket; the reason is not recorded |

**Trade-off:** duplicated ledger code. Open point: why the shared base was left out.

**Revisit when:** either ledger changes. The review listed it as a follow-up.

## <a id="d3"></a>📜 D3: Different settings on one machine

**Chosen:** the smallest non-zero cap and the longest window, hold and wait · **Where:** [`src/hscaffold/model/core/config/orchestrator/throttle/config.py:183`](../../../src/hscaffold/model/core/config/orchestrator/throttle/config.py#L183) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The stricter of each | No repository can raise a cap another set | A strict repository slows the others |
| Each repository applies its own | Each project decides for itself | The cap would not be one cap for the machine, which REQ-T06-28 asks |

**Trade-off:** a repository may be held to another's limits.

**Revisit when:** the specifications define which repository's settings win.

## <a id="d4"></a>📜 D4: A failing throttle or a long wait

**Chosen:** a forced start with a warning · **Where:** [`src/hscaffold/engine/orchestrator/limit/throttle/throttle.py:452-466`](../../../src/hscaffold/engine/orchestrator/limit/throttle/throttle.py#L452-L466) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Forced start | The throttle never blocks the work (REQ-T06-28) | The cap can be exceeded, and the warning stays with that run's throttle |
| Fail or keep waiting | The cap holds | A broken folder would stop all work |

**Trade-off:** the cap is best effort under failure.

**Revisit when:** the run journal and progress report are wired, so a forced start is visible.

## <a id="d5"></a>📜 D5: Who builds the throttle of a run

**Chosen:** `AgentRunFactory.create()` builds one per run, keyed on the resolved worktree path · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/factory/factory.py:60-64`](../../../src/hscaffold/engine/orchestrator/run/agent/factory/factory.py#L60-L64) · **Source:** plan (K17)

| Option | For | Against |
| --- | --- | --- |
| ✅ Built by the factory | Every caller is capped without changes | No `run` is passed, so giving back a stopped run's slots cannot match them |
| A caller passes one throttle, with the run id and a repository key | Stopped runs could be released | No caller in `src/` passes one yet |

**Trade-off:** `give_back_run` works on a throttle built by hand only.

**Revisit when:** the record of a hand stop is built (T9.54): the run id and a repository key are needed.

## <a id="d6"></a>📜 D6: The name of a run's scratch folder

**Chosen:** `<task id>-<uuid4 hex>` inside `<worktree>.tmp`, fixed in `__init__` · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/agent.py:96`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L96) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Unique folder per run | Two runs of one worktree never remove each other's files | Long folder names |
| One `<worktree>.tmp` per worktree | Shorter | A closing run removes another's files |
| Name made in `initialize()` | Made with the folder | `close()` would need to cope with no name |

**Trade-off:** long names for isolation, and a name that always exists, so `close()` is safe before `initialize()`.

**Revisit when:** path length limits bite on a supported platform.

## <a id="d7"></a>📜 D7: Knowing what `create()` made

**Chosen:** the outcome of `mkdir`, where `FileExistsError` means it was not made · **Where:** [`src/hscaffold/engine/orchestrator/run/scratch/scratch.py:54-76`](../../../src/hscaffold/engine/orchestrator/run/scratch/scratch.py#L54-L76) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Outcome of `mkdir` | Two concurrent instances cannot both claim a folder | Needs a small helper |
| `is_dir()` then `mkdir(exist_ok=True)` | Fewer lines | Another run can make the folder between the two calls |

**Trade-off:** one helper for correct ownership.

**Revisit when:** ownership of folders is no longer needed.

## <a id="d8"></a>📜 D8: Making a run's own folder

**Chosen:** without parents, and one retry of `create()` on `FileNotFoundError` · **Where:** [`src/hscaffold/engine/orchestrator/run/scratch/scratch.py:78-89`](../../../src/hscaffold/engine/orchestrator/run/scratch/scratch.py#L78-L89) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ No parents, retry once | A shared folder removed by a sibling is remade and recorded | A second removal in the retry raises |
| `mkdir(parents=True)` | No retry | Remakes the shared folder unrecorded, so `remove()` leaves it behind |

**Trade-off:** a rare race can still fail after one retry.

**Revisit when:** that failure is seen.

## <a id="d9"></a>📜 D9: Removing the shared folder

**Chosen:** `os.rmdir`, with `ENOTEMPTY` logged at `DEBUG` · **Where:** [`src/hscaffold/engine/orchestrator/run/scratch/scratch.py:104-118`](../../../src/hscaffold/engine/orchestrator/run/scratch/scratch.py#L104-L118) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `rmdir` and filter on `errno` | Atomic against a sibling creating its folder; no warning on overlapping runs | An error code to check |
| List first, remove when empty | Reads plainly | A sibling can create its folder between the two |
| Warn on every failure | Simpler | A warning on every overlapping run |

**Trade-off:** an empty shared folder can remain when its creator closes first.

**Revisit when:** empty folders left beside worktrees become a nuisance.

## <a id="d10"></a>📜 D10: Cleaning the scratch folder of a check tree

**Chosen:** `DoneTree._empty_scratch()` deletes `<tree>.tmp` after `ScratchFolder.remove()` · **Where:** [`src/hscaffold/module/ticket/done/check/tree/tree.py:138-151`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L138-L151), called at [`src/hscaffold/module/ticket/done/check/tree/tree.py:330`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L330) · **Source:** K19, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ The tree empties its own folder | `ScratchFolder` keeps its rule of deleting only what it made, which other runs rely on; files of a killed run go too | Anything a person put in `<tree>.tmp` is deleted |
| `ScratchFolder.remove()` deletes folders it did not make | One place | Breaks the rule other runs rely on |
| Call `create()` before `remove()` | Reuses the class | Makes the folder only to claim it |

The review had asked to keep the old removal when `run` is `None`. The removal is now limited to what the instance made in every mode, and the tree makes up for it, which is tested at [`tests/module/ticket/done/check/tree/test_scratch.py:45`](../../../tests/module/ticket/done/check/tree/test_scratch.py#L45).

**Trade-off:** the tree owns `<tree>.tmp` entirely.

**Revisit when:** something else starts to use that folder.

## <a id="d11"></a>📜 D11: Telling a child process that a slot is held

**Chosen:** the environment variable `HSCAFFOLD_HEAVY_SLOT` · **Where:** [`src/hscaffold/module/ticket/done/check/slot/slot.py:109-120`](../../../src/hscaffold/module/ticket/done/check/slot/slot.py#L109-L120) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A variable | A child never waits for its parent (REQ-T06-31); inherited by default | Any value counts, and a test suite run under the engine sees it too |
| The child takes a slot of its own | No trust in the environment | A child can wait on its parent until it times out |

**Trade-off:** the variable is trusted. The specifications do not name the mechanism.

**Revisit when:** a specification names another mechanism.

## <a id="d12"></a>📜 D12: One end-to-end run at a time

**Chosen:** a repository-wide `FileLock`, taken after a heavy slot and held only around the `e2e` step · **Where:** [`src/hscaffold/module/ticket/done/check/lock/lock.py:72-84`](../../../src/hscaffold/module/ticket/done/check/lock/lock.py#L72-L84) · **Source:** plan (REQ-T06-31)

| Option | For | Against |
| --- | --- | --- |
| ✅ Lock inside a slot, `e2e` by command name | Two holders never wait on each other; language packs already use `e2e` | The lock is not passed to children, so a nested check with an `e2e` step would wait |
| Lock inherited like the slot | A nested check would not wait | Was not built; no reason is recorded |

**Trade-off:** nested end-to-end checks are not covered.

**Revisit when:** a done check runs another done check with an end-to-end step.

## <a id="d13"></a>📜 D13: No heavy slot at hand-back

**Chosen:** give up after `hand-back-wait-s` and leave the check to the done check with a note · **Where:** [`src/hscaffold/module/rule/hook/check/check.py:277-288`](../../../src/hscaffold/module/rule/hook/check/check.py#L277-L288) · **Source:** plan (REQ-T06-31)

| Option | For | Against |
| --- | --- | --- |
| ✅ Give up and note it | The worker is not held for ever; the done check still runs the check | The worker is not told of that check's failures |
| Wait without limit | Every check runs at hand-back | The worker can be blocked indefinitely |

**Trade-off:** later feedback on a busy machine.

**Revisit when:** the AI tool's hook timeout is shown to be shorter than the wait.

## <a id="d14"></a>📜 D14: A rate-limit report during a hold

**Chosen:** return the active hold and write nothing · **Where:** [`src/hscaffold/engine/orchestrator/limit/credit/check.py:349-351`](../../../src/hscaffold/engine/orchestrator/limit/credit/check.py#L349-L351) · **Source:** plan (REQ-T06-28)

| Option | For | Against |
| --- | --- | --- |
| ✅ Write nothing | Answers that arrive together do not lengthen the hold or raise the back-off | A longer delay given by a later answer is ignored |
| Keep the later end, as before | Honours the longest delay | A hold can be lengthened while active |

**Trade-off:** a later, longer delay is lost.

**Revisit when:** a provider's later answers must be honoured.

## <a id="d15"></a>📜 D15: New keys in the dumped configuration

**Chosen:** `throttle` and `hand-back-wait-s` are left out while unset · **Where:** [`src/hscaffold/model/core/config/orchestrator/config.py:325-326`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L325-L326) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave out | Today's `harness.yaml` and its tests are unchanged (D47) | The defaults are not visible in the file |
| Write them with their defaults | Visible | Changes every dumped configuration |

**Trade-off:** defaults live in the model.

**Revisit when:** the Proposed keys become accepted and should be written.

## <a id="d16"></a>📜 D16: A test blocked by another task's file

**Chosen:** keep the failing test and report `DoneTree` as the blocker · **Where:** [`tests/module/ticket/done/check/tree/test_scratch.py:34`](../../../tests/module/ticket/done/check/tree/test_scratch.py#L34) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep and report | Guards REQ-T06-31 criterion 4 and removal with the tree; follows TKT-19 | The done check is red until the file is fixed |
| Weaken the test or clean from within it | Green at once | The test would no longer guard the behaviour |

**Trade-off:** one red round.

**Revisit when:** not applicable, the blocker was fixed.

## <a id="d17"></a>📜 D17: The ownership cases of the scratch folder

**Chosen:** `pytest.mark.parametrize` over `run` · **Where:** [`tests/engine/orchestrator/run/scratch/test_scratch.py:63-86`](../../../tests/engine/orchestrator/run/scratch/test_scratch.py#L63-L86) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrise | Less duplication, as [`AGENT.md`](../../../AGENT.md) asks | The `run=None` cases first failed on the missing argument, not on an assertion |
| Separate tests without `run` | They fail on behaviour alone | Duplicated tests |

**Trade-off:** a less telling failure before the code existed.

**Revisit when:** the two forms of the folder diverge.

## <a id="d18"></a>📜 D18: The retry and the removal warning

**Chosen:** no test for the single retry of `create()` or the warning of `remove()` on `OSError` · **Where:** [`src/hscaffold/engine/orchestrator/run/scratch/scratch.py:148-150`](../../../src/hscaffold/engine/orchestrator/run/scratch/scratch.py#L148-L150) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ No test | Neither was in the task's cases | Two paths are unproven |
| A race with threads | Exercises the retry | Flaky |
| Permission bits | Provokes the `OSError` | They behave differently on Windows and as root |

**Trade-off:** two untested paths.

**Revisit when:** either path causes a fault.

## <a id="d19"></a>📜 D19: How the agent tests read a run's folder

**Chosen:** `run.scratch.path` for two runs and a pre-existing folder, the agent's own variables for the environment test · **Where:** [`tests/engine/orchestrator/run/agent/agent/test_scratch.py:91-149`](../../../tests/engine/orchestrator/run/agent/agent/test_scratch.py#L91-L149) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ The pinned attribute | Both runs initialised without starting processes; the environment test still proves what the agent sees | Relies on an attribute |
| Child processes' output, or listing `<worktree>.tmp` | Black box | Starts processes, or infers which folder is whose |

**Trade-off:** tests depend on the interface.

**Revisit when:** the attribute changes.

## <a id="d20"></a>📜 D20: The pre-existing shared folder case

**Chosen:** parametrise over an empty folder and one holding the person's file · **Where:** [`tests/engine/orchestrator/run/agent/agent/test_scratch.py:131-132`](../../../tests/engine/orchestrator/run/agent/agent/test_scratch.py#L131-L132) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Both cases | The empty one catches a "remove when empty" version that deletes a folder it did not make | One more short case |
| Folder with a file only | Shorter | Misses that mistake |

**Trade-off:** one extra case.

**Revisit when:** ownership rules change.

## <a id="d21"></a>📜 D21: How the orchestrator README describes the folders

**Chosen:** the shared folder `<worktree>.tmp` and each run's folder inside it · **Where:** [`src/hscaffold/engine/orchestrator/README.md:581-599`](../../../src/hscaffold/engine/orchestrator/README.md#L581-L599) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Both folders | Matches what `remove()` deletes and what a left shared folder means | A longer section |
| The old one-folder text | Shorter | The code no longer does that |
| The run folder only | Shorter | Leaves the shared folder unexplained |

**Trade-off:** length. Two follow-ups on this section remain, listed in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** those follow-ups are fixed.

## 🧐 Assumptions behind the choices

None.
