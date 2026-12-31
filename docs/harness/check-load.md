# The load of the checks

How the ticket harness keeps its checks from overloading the machine they run on: one queue for the heavy work, a
light check when a worker stops, the full gate in the verifier, and no process left behind. The rules are
[TKT-6](rules/tkt-6.md) (done), [TKT-13](rules/tkt-13.md) (hooks), [TKT-16](rules/tkt-16.md) (several tickets at once)
and [TKT-27](rules/tkt-27.md) (cleaning up).

## Why

On 2026-12-01, with one or two tickets verifying, the load of the machine reached 100 to 150 on 22 cores, and its
30 GiB of memory and its swap filled up. Reading the code gave three causes:

- **Every check made its own clean tree.** `checks.py` ran every step in a fresh worktree of about 94,000 files, with a
  new `.venv` for every package, mypy cold, `pytest tests -n 2` (2,413 tests, about 8 minutes), `pnpm install`, image
  builds and the end-to-end stack. The SubagentStop hook made another clean tree in the worktree of every worker and
  fixer, up to 8 at once (`MAX_PARALLEL` of `ticket-run.js`), and ran the whole repository suite for any file CI's
  `repository` flag selects: a doc-writer's `.md` under `.claude/` ran 2,413 tests. Only the end-to-end step had a
  lock.
- **A check that ran out of time was killed alone.** `subprocess.run` kills the command it started, not its
  children: pytest-xdist workers, node and docker processes kept running after their check had ended.
- **A verifier relaunched the checks on top of themselves.** Its definition told it to run `checks.py` again in the
  background after its 600 s Bash call timed out: one relaunched `nohup checks.py` seconds after its run was killed,
  while the first run's processes still ran.

## The heavy work

| Work | Started by | Heavy because | Now |
| --- | --- | --- | --- |
| `checks.py --ticket <ID>`, the code checks | the verifier, once per round | a clean tree, a new `.venv`, mypy and pytest on every selected package, `pytest tests`, pnpm, image builds and Trivy | holds a heavy-work slot from its clean tree to its removal |
| The end-to-end step of `checks.py` | `checks.py` | `compose up` of every image, Playwright on 4 workers | holds the end-to-end lock as well, inside its slot |
| The SubagentStop hook, `check_touched.py` | every worker and fixer that stops | ruff, mypy, pytest, pnpm on the worker's change | runs in the worker's worktree, only the changed parts' checks, holding a slot |
| A reused verdict of `checks.py` | the verifier | nothing: the documents only | holds no slot |
| A push run of `checks.py --push` on an unchanged own tree | the verifier, after the push approval | a clean tree merged onto `origin/develop` and `tests/convention` only | holds a heavy-work slot |
| A hook run on documentation only | a doc-writer that stops | nothing | runs nothing |

## The slot queue

`HeavySlots` ([`heavy_slots.py`](../../.claude/scripts/bootstrap_harness/checks/load/heavy_slots.py)) is a machine-wide
counting semaphore on the generic `SlotLock`
([`slot_lock.py`](../../.claude/scripts/bootstrap_harness/checks/load/slot_lock.py)):

1. Its slots are the files `<git common dir>/erp/locks/heavy/slot-1.lock` to `slot-<N>.lock`. Every checkout, worktree
   and clean tree of the repository shares git's common directory, so every harness process on the machine finds the
   same files.
2. A run opens every slot file and tries `fcntl.flock(LOCK_EX | LOCK_NB)` on each. The first it gets is its slot; it
   writes in it its process id, what it runs (`checks.py T1.40`, `hook T1.40 <worktree>`) and since when.
3. When every slot is held, the run writes the same line in `waiting-<pid>.txt` beside the slots, sleeps 2 s and tries
   again: no busy loop. Every minute it logs, on stderr, what it waits for and who holds each slot.
4. The run holds its slot for the whole of its heavy work, and releases it in a `finally`. **It never deadlocks**: the
   kernel releases a `flock` when its process ends, `SIGKILL` included, and the next waiting run takes the slot.
5. A run that holds a slot sets `HS_HEAVY_SLOT_HELD` for its children, so that a harness command it starts (a test of
   `checks.py` or of the hook, in the suite it runs) takes no second slot and never waits for its own parent.
6. The end-to-end lock (`E2eLock`, [`e2e_lock.py`](../../.claude/scripts/bootstrap_harness/checks/kinds/infra/e2e/e2e_lock.py))
   is a `SlotLock` of one slot, `<git common dir>/erp/locks/e2e.lock`, taken inside a heavy slot, always after it: two
   `checks.py` runs may hold the two heavy slots at once, but only one runs Playwright at a time, and the two locks
   never wait on each other in a circle.

The hook gives up after 1,200 s without a slot (`TouchedChecksRunner.WAIT_LIMIT_S`): it runs no command, says so in a
note, and leaves the checks to the verifier, before Claude Code's own timeout of the hook (1,800 s) would cut it.

```mermaid
flowchart TD
    V["verifier: checks.py --ticket ID<br/>(foreground, once, --push after the approval)"] --> R{"verdict reused whole?"}
    R -- yes --> D["documents checked, no slot"]
    R -- no --> Q
    W["worker stops:<br/>check_touched.py"] --> O{"only documentation?"}
    O -- yes --> N["nothing runs"]
    O -- no --> P{"a command planned?"}
    P -- no --> B["built-in checks only"]
    P -- yes --> Q["take one of HS_HEAVY_SLOTS<br/>&lt;git common dir&gt;/erp/locks/heavy/slot-n.lock"]
    Q -- "all held" --> S["wait: try every 2 s,<br/>log holders every 60 s"]
    S --> Q
    Q -- "slot taken" --> C["checks run, each command<br/>in its own process group"]
    C --> E{"end-to-end step?"}
    E -- yes --> L["also take e2e.lock<br/>(one Playwright at a time)"]
    E -- no --> F["release the slot in finally"]
    L --> F
    C -. "timeout, SIGTERM, SIGKILL" .-> K["whole group: SIGTERM, then SIGKILL after 5 s<br/>(watchdog if the harness process died)"]
```

## The hook's scope and the verifier's gate

The hook ([`touched_checks_runner.py`](../../.claude/scripts/bootstrap_harness/hooks/touched/touched_checks_runner.py),
[`check_selectors.py`](../../.claude/scripts/bootstrap_harness/hooks/touched/selection/check_selectors.py),
[`layer-checks.json`](../../.claude/hooks/layer-checks.json)) is a light, early check. It runs in the worker's own
worktree, which keeps its `.venv` and `node_modules` from one stop to the next:

| Change | The hook runs | The verifier's `checks.py` runs |
| --- | --- | --- |
| Only documentation: `.md` (`.claude/**/*.md` too), `docs/`, a `README`, `.graphify/` | nothing | the documents' checks |
| Python of a package | ruff on the files, mypy on the package, its own `tests/`, `tests/convention` | ruff, mypy, `tests/` and every package CI selects (all of them for a shared change) |
| Harness Python (`.claude/`, `.github/scripts/`) | ruff, `tests/convention`, the changed test folders of `tests/` | ruff and the whole `tests/` suite |
| A front end | lint, type check and tests of the front ends CI selects; `pnpm install` only where `node_modules` is missing | the same in its clean tree, after `pnpm install` |
| Tests only (written first) | their load: collection, type check, Playwright listing | everything above |

**Why no clean tree in the hook.** The hook made one so that a file the worktree built but git ignores could not hide
a failure (T0.15's `dist/tokens.css`, built in the worker's worktree, missing from a clean checkout). The verifier's
`checks.py` still makes its clean tree and catches exactly that, so the hook no longer pays for a checkout of about
94,000 files and a new `.venv` at every stop of every worker. The ticket's earlier waves are already in the worker's
worktree (`ticket_tree.py start` copies them), so the worktree is the tree the clean tree was built from.

## Process groups

`GroupRuns` ([`group_runs.py`](../../.claude/scripts/bootstrap_harness/checks/load/group_runs.py)) runs every command of
`checks.py` (through `CheckCommands.run`) and of the hook:

1. Each command starts a session of its own (`start_new_session=True`), so its process group holds every process it
   starts: pytest and its xdist workers, uv, node, docker.
2. When the command runs past its timeout (600 s in the hook; in `checks.py`, 4800 s or the time left before the
   run's deadline, whichever is shorter), the whole group gets `SIGTERM`, then `SIGKILL` after 5 s, and the output
   read so far is returned with exit code 124.
3. When the command ends with processes of its group still running, they are killed the same way.
4. While a command runs, `SIGTERM` and `SIGHUP` raise `SystemExit` in the harness process, and `SIGINT` raises
   `KeyboardInterrupt`, so its `finally` blocks kill the group, release the slot and remove the clean tree.
5. A harness process killed outright cannot clean up, and its command's group, in a session of its own, is out of
   reach of a kill sent to the harness process's group. So each harness process has one watchdog, a small Python
   process in its own session that ignores `SIGTERM`, `SIGINT` and `SIGHUP` and reads `+<pgid>` and `-<pgid>` lines on a
   pipe. The kernel closes the pipe when the harness process ends, however it ends, and the watchdog then kills every
   group still listed.

The verifier runs `checks.py` once, in the foreground, in one Bash call of at most 7200000 ms (2 hours)
([`verifier.md`](../../.claude/agents/verifier.md)). It never relaunches it: a call that times out is one failure
flagged `environment`, and the workflow stops the run for the person. The Bash tool's own limit is 10 minutes by default, less than one full gate
(`pytest tests` alone took about 8 minutes on 2026-12-01, before any wait for a slot). `.claude/settings.json` raises it
with `"env": {"BASH_MAX_TIMEOUT_MS": "7200000"}`, and the verifier's timeout matches it, so only a gate that runs
past 2 hours, its wait for a slot included, stops the run. The same `env` sets `BASH_DEFAULT_TIMEOUT_MS` to 600000 ms,
for the calls that set no timeout (TKT-7).

## The deadline of a run

`checks.py` ends inside that Bash call by itself (L-201), with these bounds of `CheckCommands`
([`check_commands.py`](../../.claude/scripts/bootstrap_harness/checks/check_commands.py)):

| Bound | Value | Holds |
| --- | --- | --- |
| `DEADLINE_S` | 6600 s | The whole run, counted from its start: the wait for a heavy-work slot, the clean tree and every command |
| `TIMEOUT_S` | 4800 s | One command, at most: at least three times the longest `pytest` run recorded in a ticket's evidence, the load margin of the full suite on a loaded machine |
| `CLEANUP_TIMEOUT_S` | 120 s | Each git command that removes the clean tree, which runs even past the deadline |

- Each command gets `TIMEOUT_S` or the time left before the deadline, whichever is shorter, so one long command may
  use more than half of the run, and the run never outlives its deadline. A command the deadline cuts is timed out as
  any other (exit code 124, its whole group killed); a command the deadline leaves no time for is not started, and is
  reported timed out.
- The wait for a slot ends at the deadline: the run then has one failure, `heavy slot`, flagged `environment`, and
  runs no check.
- The 600 s between the deadline and the Bash call's 7200 s hold the kill of the command the deadline cut (5 s of
  grace, 5 s to read its output), the two cleanup commands and the removal of the tree's files.
- Before, the cap of one command was the only bound on a run, so it was held to half of the Bash call, 3600 s; the
  suite took up to 1256 s (T9.67, T9.35), and the cap could neither keep three times that nor rise.

## Settings

| Variable | Default | Effect |
| --- | --- | --- |
| `HS_HEAVY_SLOTS` | `2` | How many runs of `checks.py` and of the hook do heavy work at once on the machine. A value that is not a whole number of at least 1 is ignored, with a warning |
| `HS_HEAVY_SLOT_HELD` | unset | Set by the harness for the children of a slot holder: a harness command started under it takes no slot. Never set it by hand |
| `HS_HARNESS_LOG_LEVEL` | `WARNING` | The level of the harness commands' logs on stderr: `INFO` shows each slot taken |

## Who holds a slot, and who waits

From any checkout or worktree of the repository:

```bash
locks="$(git rev-parse --path-format=absolute --git-common-dir)/erp/locks"
head "$locks"/heavy/slot-*.lock "$locks"/e2e.lock 2>/dev/null   # the holders: pid, what, since when
head "$locks"/heavy/waiting-*.txt 2>/dev/null                    # the runs waiting for a slot
lslocks | grep "$locks"                                          # the processes the kernel says hold them
```

An empty slot file is a free slot. A waiting run also logs every minute, on stderr, the holders it waits for.

## VS Code

`.vscode/settings.json` is the one tracked file of `.vscode/` (`.gitignore` keeps the rest local to each person). It
keeps VS Code's file watcher, its search and its Python analysis off `**/.claude/worktrees/**`, the workers'
worktrees, which once held 142 worktrees, 124 GB and 14 million files inside the repository folder, and off the
`.venv`, `node_modules` and tool caches. The `.graphify/` graphs (about 20 MB of committed SVG and reports) are left out
of the search only, since they are small enough to watch. Nothing is hidden from the explorer (`files.exclude`).

## Tests

- [`tests/harness/checks/load/test_heavy_slots.py`](../../tests/harness/checks/load/test_heavy_slots.py): a run beyond
  the slots starts only once another ends, a killed holder frees its slot, a waiting run says what it waits for and
  who holds the slot, a wait limit ends the wait, a run under a holder takes no slot, `HS_HEAVY_SLOTS` sets the
  number, the slots are in git's common directory.
- [`tests/harness/checks/load/test_group_runs.py`](../../tests/harness/checks/load/test_group_runs.py): a timed-out
  command's grandchild is dead afterwards, a command that ends leaves no child, a harness process stopped by
  `SIGTERM` or killed by `SIGKILL` takes its command's whole group with it.
- [`tests/harness/checks/load/test_timeout_room.py`](../../tests/harness/checks/load/test_timeout_room.py): the cap
  of one command holds three times the longest recorded suite run and fits in the run's deadline, and the deadline
  with its cleanup fits in the verifier's Bash call.
- [`tests/harness/checks/load/test_run_deadline.py`](../../tests/harness/checks/load/test_run_deadline.py): a second
  command gets only the time left, a run never outlives its deadline, a command past it is not started, a command it
  cuts leaves no process, the cleanup still runs past it, and the wait for a slot ends at it with a verdict flagged
  `environment`.
- [`tests/harness/check_touched/runs/test_check_touched_scope.py`](../../tests/harness/check_touched/runs/test_check_touched_scope.py)
  and [`test_check_touched_worktree.py`](../../tests/harness/check_touched/runs/test_check_touched_worktree.py): the
  hook runs nothing for documentation, never the whole `tests/`, runs in the worktree with no clean tree, and holds a
  slot.
- [`tests/harness/wiring/test_agent_definitions.py`](../../tests/harness/wiring/test_agent_definitions.py): the
  verifier runs `checks.py` once and never relaunches it.
- [`tests/ci/gitignore/test_vscode_settings.py`](../../tests/ci/gitignore/test_vscode_settings.py): the VS Code
  settings are tracked and keep the watcher off the worktrees.
