# 🎫 T3.14: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One reading of the `files` globs for the gate and the integration, checked against one fixture (acceptance criterion 1 of [TICKET.md](TICKET.md)).
- A run that meets no blocker makes the same calls as before, and the existing tests pass (criterion 9, D47).
- Bootstrap harness only, Python 3.13 and Linux, removed after P5 ([`AGENT.md`](../../../AGENT.md), D34): the Python follows the AGENT.md rules, the JavaScript mirrors it.
- Temporary files are never left behind (TKT-27); a worker may change only its own files (TKT-19).
- A ticket states nothing the specifications do not state (TKT-8): REQ-T06-10 and REQ-T06-11 bound the scope.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the glob reading lives | One pure `PlanFileGlobs`, mirrored in JavaScript | Patch each reader separately | Two implementations to keep aligned |
| [📜 D2](#d2) | How a blocker is read | One `routeBlocker` behind every caller | Patch each filter with `ownersOf` | A mixed entry is split path by path |
| [📜 D3](#d3) | Brace and glob matching | Hand-built expansion and segment matcher | Regex translation or a glob library | More code, exact `**` semantics |
| [📜 D4](#d4) | `TeamRecord.owner_of` | Delegates to `PlanFileGlobs.covers` | Keep its own prefix reading | Widens a write permission |
| [📜 D5](#d5) | Retry of an unfinished agent | One shared `askOnce` | Duplicate the retry in workers and fixers | One extra top-level function |
| [📜 D6](#d6) | Waves after the retry | Keep every entry not retried | Keep the old filter | Failed entry stops the wave |
| [📜 D7](#d7) | Problems for an owner that has not run | `keepWaiting` and `waitingFor`, deduplicated | Push to `waiting` at each call site | Same-wave problems stay undelivered |
| [📜 D8](#d8) | Root files in `pathsOf` | Keep a bare name a task lists exactly | A separate lookup in `ownersOf` | Every caller sees root files |
| [📜 D9](#d9) | Order of the coverage test in `_planned` | Glob coverage first | After the tail loop | None in result |
| [📜 D10](#d10) | How tests drive the code | Child process, node and the whole workflow | Direct calls of classes | Slower, no dependence on renames |
| [📜 D11](#d11) | Test data | Parametrised cases, a fixture read once | Separate methods, fixtures or conftest | Module-level load in test code |
| [📜 D12](#d12) | The two stale existing tests | Updated to the new reading | Revert the sources | An exception to criterion 9 |

## <a id="d1"></a>📜 D1: Where the glob reading lives

**Chosen:** `PlanFileGlobs`, mirrored in `ticket-run.js` · **Where:** [`plan_file_globs.py:12`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py#L12), [`ticket-run.js:598`](../../../.claude/workflows/ticket-run.js#L598) · **Source:** PLAN, K09, K10, K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One Python class plus a JavaScript mirror, one fixture | The gate and the integration share it (criterion 1); one class per entity as AGENT.md asks; the fixture ([`glob-readings.json`](../../../tests/harness/plan_paths/globs/glob-readings.json)) keeps both aligned | The workflow cannot import Python, so two codes exist |
| Patch the gate, the integration and the workflow each | Smaller diffs | The three would drift; this drift is what the ticket fixes |

**Trade-off:** two implementations, held together only by a shared fixture. They already differ on malformed entries (review follow-up 2).

**Revisit when:** the workflow can call the Python reading, or P5 removes the bootstrap harness.

## <a id="d2"></a>📜 D2: How a blocker is read

**Chosen:** `routeBlocker`, reused by `blockersOf`, the waves, refused hand-offs, left-out files, `laterOnly`, `unownedBlockers` and `ownOnly` · **Where:** [`ticket-run.js:631`](../../../.claude/workflows/ticket-run.js#L631) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One router | The same routing everywhere; a mixed entry is split path by path | A mixed entry is no longer refused as a whole; behaviour change to check |
| Patch each filter with `ownersOf` | Smaller change per filter | Seven readings to keep equal |

**Trade-off:** a path is "own" only through `globCovers`, so a folder above the task's files is unowned (review follow-up 1).

**Revisit when:** follow-up 1 is fixed with `ownersOf(path)` including `by.id`.

## <a id="d3"></a>📜 D3: Brace and glob matching

**Chosen:** recursive expansion of the first top-level group, and a hand-built segment matcher · **Where:** [`plan_file_globs.py:91-114`](../../../.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py#L91-L114), [`ticket-run.js:573`](../../../.claude/workflows/ticket-run.js#L573) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Hand-built | `**` is zero or more segments; a folder above covers the path exactly as the gate does; no dependency | More code |
| Regex-only translation | Short | Zero-segment `**` and the folder-above rule are awkward |
| A third-party glob library | Less code | A dependency in a harness meant to be standard library only, and none in JavaScript that matches Python |

**Trade-off:** more code to maintain for exact semantics.

**Revisit when:** a nested or malformed brace case needs a rule the matcher lacks.

## <a id="d4"></a>📜 D4: `TeamRecord.owner_of`

**Chosen:** delegate to `self.globs.covers`, `globs` injected before `logger` · **Where:** [`team_record.py:215-229`](../../../.claude/scripts/bootstrap_harness/team/team_record.py#L215-L229) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Delegate | One reading with the gate; swappable in tests | A new import from `plans.paths` into `team`; a widened permission |
| Keep the local reading | No permission change | Breaks criterion 1 |
| Build `PlanFileGlobs` inline | No constructor change | Not swappable |

**Trade-off:** `ownership_guard` now lets an entry without a trailing slash own what is below it, and globs too. The mode is dormant here.

**Revisit when:** the agent-team mode is used (TKT-32), or the person rejects the widening (follow-up 4).

## <a id="d5"></a>📜 D5: Retry of an unfinished agent

**Chosen:** `askOnce` · **Where:** [`ticket-run.js:333`](../../../.claude/workflows/ticket-run.js#L333) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared helper | Log, note and failed result exist once | One top-level function beyond the interface |
| Duplicate in `runTasks` and `runFixers` | Each stays local | Two copies of the failure rule |

**Trade-off:** a first empty reply followed by `blocked` is retried again by the wave, up to four calls (follow-up 6).

**Revisit when:** follow-up 6 is fixed, or the measure of one retry is relaxed.

## <a id="d6"></a>📜 D6: Results after the waves' retry

**Chosen:** `results.filter(r => !retry.includes(r))` · **Where:** [`ticket-run.js:345`](../../../.claude/workflows/ticket-run.js#L345) (wave loop) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep every entry not retried | A failed-with-cause entry stays and stops the wave; same outcome otherwise | Reading the filter takes care |
| Old filter (done or held) | Unchanged | Drops the failed entry and hides it |

**Trade-off:** none for other entries, as the retried set was exactly the non-done, non-held ones.

**Revisit when:** a new status joins the results.

## <a id="d7"></a>📜 D7: Problems for an owner that has not run

**Chosen:** `keepWaiting` and `waitingFor` · **Where:** [`ticket-run.js:300-310`](../../../.claude/workflows/ticket-run.js#L300-L310) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers, deduplicated | One place owns the duplicate rule, so a problem reported twice is told once | Same-wave problems are never delivered (follow-up 5) |
| Push at each call site | Fewer helpers | Duplicates |

**Trade-off:** today such problems are dropped, so it is no regression.

**Revisit when:** follow-up 5 is done.

## <a id="d8"></a>📜 D8: Root files in `pathsOf`

**Chosen:** `tasks.some(t => t.files.includes(f))` keeps an exact bare name · **Where:** [`ticket-run.js:525`](../../../.claude/workflows/ticket-run.js#L525) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ In `pathsOf` | Every caller sees root files; the bare-name exclusion stays for unlisted names | `pathsOf` has a second rule |
| A lookup in `ownersOf` | Local | Callers of `pathsOf` would miss root files |

**Trade-off:** a bare name not listed by any task is still excluded.

**Revisit when:** root-file blockers are routed in another way.

## <a id="d9"></a>📜 D9: Order in `_planned` and `_entries`

**Chosen:** glob coverage first; braces expanded with a flattened comprehension · **Where:** [`stale_plan_paths.py:181-195`](../../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py#L181-L195) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Coverage first | The tail logic stays untouched | None: any match returns True |
| After the tail loop | Same result | Edits the existing loop's flow |

**Trade-off:** the comprehension in `_entries` is denser than a loop.

**Revisit when:** the tail reading is removed.

## <a id="d10"></a>📜 D10: How the tests drive the code

**Chosen:** child process for the gate ([`test_stale_plan_path_globs.py`](../../../tests/harness/plan_paths/globs/test_stale_plan_path_globs.py)), `node -e` for pure JavaScript functions ([`helpers.py`](../../../tests/harness/workflows/routing/helpers.py)), the whole workflow through `simulate` otherwise · **Source:** K02, K03, K04, K05, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Child process and node | Imports nothing K09/K10 might rename; the printed message is checked exactly; one node run and no temporary file (TKT-27) | Slower; relies on a function ending with `}` at column 0 |
| Direct call of `check_plan` | Faster, more access | Depends on names |
| Only `simulate` | Whole flow | Imprecise for pure functions |

**Trade-off:** the exact wording of `waitingFor` is not proved, only its text.

**Revisit when:** `ticket-run.js` is split into modules.

## <a id="d11"></a>📜 D11: Test data

**Chosen:** parametrised cases with ids ([`test_routing_cases.py`](../../../tests/harness/workflows/routing/test_routing_cases.py)), the fixture read once, typed helpers instead of `# type: ignore`, `JsonTypes.Object` annotations · **Source:** K01, K03, K05, K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrise | AGENT.md asks it for one behaviour; readable ids | Data in Python |
| Separate methods, a YAML file, a fixture, a conftest | Alternatives named by the workers | Parametrisation needs data at collection time |
| Backlog the file in ruff ignores | No annotations to write | Hides the breach |

**Trade-off:** K06 duplicates a `labels` helper rather than editing a file it does not own (TKT-19); K08 collects mismatches and compares with `zip(strict=True)`.

**Revisit when:** a shared helper file is owned by one task.

## <a id="d12"></a>📜 D12: The two stale existing tests

**Chosen:** update [`test_worker_record.py`](../../../tests/harness/worker_record/test_worker_record.py) and [`test_ticket_workflows.py`](../../../tests/harness/wiring/test_ticket_workflows.py) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Update the tests | The gate reading is shared; criterion 1 needs it | An exception to criterion 9 |
| Change the sources back | Tests unchanged | Breaks criterion 1 |

**Trade-off:** the person confirms this exception (follow-up 4).

**Revisit when:** the person rejects the widening.

## 🧐 Assumptions behind the choices

- The fixture was derived by hand and both implementations agree on it: supports [D1](#d1) and [D3](#d3).
- Inserting `globs` before `logger` is safe, no caller passes it by position: supports [D4](#d4).
- `None` or a plain string counts as "ended without its result", as `agent()` returns null on failure: supports [D5](#d5) and [D6](#d6).
- Node runs once with the fixture as an argument, so no temporary file is left (TKT-27): supports [D10](#d10).
- The ticket leaves out REQ-T06-10 criteria 4 to 6 and REQ-T06-11 criterion 4, which T3.15 owns: supports [D5](#d5).
- `plan_file_globs.py` was copied from an earlier attempt's worktree, reviewed as it stands: supports [D1](#d1).
