# 🎫 T3.21 plan: Credit check shared by the repositories of the machine

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📜 D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.21 moves the bootstrap harness's API throttle (TKT-35) from each repository's git common directory to one folder for the user's whole machine. The default is `$XDG_STATE_HOME/hscaffold/throttle/`, or `~/.local/state/hscaffold/throttle/` when that variable is not set. Every repository on the machine then shares one credit state: the slots, the starts per minute, the hold after a 429 and the waiting files. Each repository publishes its own `throttle` settings to `settings/<key>.json` in that folder, and the throttle uses the stricter value of the settings currently published. `HS_THROTTLE_DIR` still overrides the folder, so one repository alone throttles as before and the existing tests pass unchanged (D47).

The graph has seven tasks.

**Wave 1: three test-writer tasks.**
- K01: the machine folder and the repository identity of `ThrottleStateFile`.
- K02: the new `SharedSettingsFile` and its "stricter value" merge.
- K03: end-to-end hook tests across two real git repositories, run as processes, covering acceptance criteria 1 to 7.

**Wave 2: two implementer tasks.**
- K04: changes `throttle_state_file.py`.
- K05: creates the sub-package `throttle/shared_settings/`, because `throttle/` already holds 5 Python files.

**Wave 3: wiring and documentation.**
- K06: wires the shared settings into `ApiThrottle` and `ThrottleReport`. `AgentSlots` and the hook are unchanged.
- K07 (doc-writer, after the tests): updates the TKT-35 rule page, the progress-report page and the TKT-35 enforcers in `.claude/rules/enforcement.json`.

There is no README task: no folder of `.claude/scripts` has a `README.md`. No other ticket is open, and no task touches `src/`.

## 🧐 Assumptions

- Where the shared state lives is not given by the roadmap: the most conservative option is a folder of the user's account outside any repository (REQ-T06-09 proposes "under the user's folder"), since today's lock folder is in each repository's Git directory.
- The settings stay those of the throttle object of `.claude/harness.json` of each repository; how two repositories with different values agree is not stated, so the stricter value is taken.
- REQ-T06-09 is an orchestrator requirement; it is read here for the bootstrap harness only, as D41 says.
- The Windows and macOS test criteria of REQ-T06-09 do not apply: the bootstrap harness runs on Linux only (D34).
- No non-functional page gives this ticket a measure, so it touches no budget; no screen is touched.
- Where the shared state lives is not stated: it is `$XDG_STATE_HOME/hscaffold/throttle/` when `XDG_STATE_HOME` is set and absolute, else `~/.local/state/hscaffold/throttle/`. That is a folder of the user's account outside every repository, as REQ-T06-09 proposes and the ticket's assumption says.
- `HS_THROTTLE_DIR` keeps overriding the folder, so the existing tests of `tests/harness/throttle/` and `tests/harness/progress/report/` pass unchanged (D47, criterion 7).
- Outside a git repository the throttle stays off, as it is today (D47), even though its folder no longer lies in git's common directory.
- Two repositories with different settings agree on the stricter value, field by field:
  - `max_running` and `max_starts_per_minute` take the smallest non-zero value (0 means no cap and never wins over a cap);
  - `start_window_s`, `backoff_first_s` and `backoff_max_s` take the largest;
  - `wait_limit_s`, `max_hold_s` and `poll_s` stay each repository's own, because they bound that repository's own hook and holder, so that the throttle never blocks the work.
- A repository's identity is its resolved git common directory: the main checkout and its worktrees are one repository, and two clones are two.
- Settings a repository published count for the reader's `max_hold_s` after their last publication: that is the longest an agent of that repository can hold a slot without a hook releasing it. Stale or unreadable settings files are ignored and left in place, and publishing again overwrites them.
- The old folder `<git common dir>/erp/locks/throttle/` is neither migrated nor removed. Its holders end within `max_hold_s`, or with their session.
- Changing the shared cap does not stop or release a slot already held: running agents are never stopped (criterion 3).
- The `.claude/` folders hold no `README.md`, so TKT-29 needs no README task. Instead, the rule page `docs/harness/rules/tkt-35.md`, `docs/harness/progress-report.md` and the TKT-35 enforcers in `.claude/rules/enforcement.json` are updated (TKT-22).
- The REQ-T06-09 criteria for Windows and macOS do not apply: the bootstrap harness runs on Linux only (D34).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03) | 3 of 3 |
| 2 | [K04](#k04), [K05](#k05), [K07](#k07) | 3 of 3 |
| 3 | [K06](#k06) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the throttle's folder is one folder of the machine, outside every repository | 🧪 test-writer | none | [K04](#k04), [K07](#k07) |
| 1 | [K02](#k02) Tests: each repository publishes its throttle settings and the stricter value is used | 🧪 test-writer | none | [K05](#k05), [K07](#k07) |
| 1 | [K03](#k03) Tests: two repositories of one machine share one throttle, end to end through the hooks | 🧪 test-writer | none | [K07](#k07), [K06](#k06) |
| 2 | [K04](#k04) The throttle's state lives in one folder of the user's machine | 🐍 implementer | [K01](#k01) | [K06](#k06) |
| 2 | [K05](#k05) SharedSettingsFile: each repository publishes its throttle settings, the stricter value wins | 🐍 implementer | [K02](#k02) | [K06](#k06) |
| 2 | [K07](#k07) TKT-35 rule page, progress-report page and enforcers: one throttle for every repository of the machine | 📝 doc-writer | [K01](#k01), [K02](#k02), [K03](#k03) | none |
| 3 | [K06](#k06) ApiThrottle and ThrottleReport draw on the settings of every repository of the machine | 🐍 implementer | [K03](#k03), [K04](#k04), [K05](#k05) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the throttle's folder is one folder of the machine, outside every repository"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: each repository publishes its throttle settings and the stricter value is used"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: two repositories of one machine share one throttle, end to end through the hooks"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K04["K04 · 🐍 implementer<br/>The throttle's state lives in one folder of the user's machine"]:::implementer
    K05["K05 · 🐍 implementer<br/>SharedSettingsFile: each repository publishes its throttle settings, the stricter value wins"]:::implementer
    K07["K07 · 📝 doc-writer<br/>TKT-35 rule page, progress-report page and enforcers: one throttle for every repository of the machine"]:::doc_writer
  end
  subgraph W3["Wave 3"]
    direction TB
    K06["K06 · 🐍 implementer<br/>ApiThrottle and ThrottleReport draw on the settings of every repository of the machine"]:::implementer
  end
  K01 --> K04
  K02 --> K05
  K01 --> K07
  K02 --> K07
  K03 --> K07
  K03 --> K06
  K04 --> K06
  K05 --> K06
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the throttle's folder is one folder of the machine, outside every repository

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K04](#k04), [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/harness/throttle/test_throttle_state_file.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/throttle/test_throttle_state_file.py` collects the tests with no error. They fail on `machine_folder`/`repository_id` until K04 lands; report that as expected.

**Brief:**

Write `tests/harness/throttle/test_throttle_state_file.py`, one class `TestThrottleStateFile`, for the new default location of the API throttle's shared state. The throttle is shared by every repository of the machine, not by the checkouts of one repository only.

Specifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criterion 2: lock files under the user's folder, so that runs of several repositories share them), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (behaviour unchanged where nothing says otherwise), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (Linux only). Rule: [TKT-35](docs/harness/rules/tkt-35.md). Ticket: docs/tickets/T3.21/TICKET.md, criteria 1 and 7.

The tests must never touch the real user's folder. In every test, `monkeypatch.delenv("HS_THROTTLE_DIR", raising=False)` and point `XDG_STATE_HOME` and/or `HOME` into `tmp_path`. Make real git repositories with `subprocess.run(["git", "init", "-q", str(path)], check=True)`. Cases, as sentences:
- with `XDG_STATE_HOME` set to an absolute folder, `machine_folder()` is `<XDG_STATE_HOME>/hscaffold/throttle`;
- with `XDG_STATE_HOME` unset, empty or relative, it is `<HOME>/.local/state/hscaffold/throttle`;
- `machine_folder()` makes nothing;
- two distinct git repositories give the same `location(root)`, equal to `machine_folder()`. It lies outside both repositories, and nothing is made under either `.git/erp/locks/throttle`;
- `location(root, make=False)` returns the folder without making it, and `location(root)` makes it;
- a folder given to the constructor, or through `HS_THROTTLE_DIR`, wins for any root, as today;
- a root in no git repository gives `None`;
- `repository_id` gives two different ids for two repositories and the same id for two paths of one repository (its root and a sub-folder). It gives `str(root.resolve())` for a folder in no repository.

Follow `AGENT.md` "Tests": no `__init__.py`, test names as sentences, no mocks (`unittest.mock` is not used), typed signatures. `tests/harness/throttle/` holds 4 Python files, so this file makes 5 of 5: add no other file there.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py` (import `bootstrap_harness.throttle.throttle_state_file`), class `ThrottleStateFile` (no base class). It is changed, and every existing member keeps its signature.

- ClassVars kept: `FOLDER_ENV: ClassVar[str] = "HS_THROTTLE_DIR"`; `SUBFOLDER: ClassVar[str] = "throttle"`; `LOCK: ClassVar[str] = "state.lock"`; `STATE: ClassVar[str] = "state.json"`; `WAITING_PREFIX: ClassVar[str] = "waiting-"`; `WAITING_PATTERN: ClassVar[Pattern[str]]`.
- New ClassVars: `MACHINE_ENV: ClassVar[str] = "XDG_STATE_HOME"`; `MACHINE_FALLBACK: ClassVar[Tuple[str, str]] = (".local", "state")`; `OWNER: ClassVar[str] = "hscaffold"`.
- `__init__(self, folder: Optional[Path] = None, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None`: unchanged. `folder` defaults to `HS_THROTTLE_DIR` when it is set and not empty, else `None`. `repository` is `bootstrap_harness.checks.check_repository.CheckRepository`, with `common_dir(root: Optional[Path] = None) -> Optional[Path]`.
- NEW `def machine_folder(self) -> Path`: `Path(os.environ["XDG_STATE_HOME"]) / "hscaffold" / "throttle"` when `XDG_STATE_HOME` is set, not empty and absolute; else `Path.home() / ".local" / "state" / "hscaffold" / "throttle"` (`Path.home()` reads `HOME`). Makes nothing and never raises.
- CHANGED `def location(self, root: Path, make: bool = True) -> Optional[Path]`:
  - A folder given (constructor argument or `HS_THROTTLE_DIR`) is returned for any root, as today.
  - Otherwise it returns `None`, with a WARNING log, when `root` is in no git repository (`common_dir(root)` is `None`).
  - Else it returns `machine_folder()`: the same folder for every repository and worktree of the machine, never a folder in git's common directory.
  - The folder (parents included) is made only when `make` is `True`. `make=False` makes nothing.
- NEW `def repository_id(self, root: Path) -> str`: `str(common_dir.resolve())` of the checkout's git common directory, so the main checkout, its sub-folders and its worktrees give one id, and two repositories give two ids. It gives `str(root.resolve())` when `root` is in no git repository. Never raises.
- Unchanged:
  - `locked(self, folder: Path) -> Iterator[None]` (context manager);
  - `read(self, folder: Path) -> ThrottleState`;
  - `write(self, folder: Path, state: ThrottleState) -> None`;
  - `mark_waiting(self, folder: Path, agent: str, since: float, reason: str) -> None`;
  - `clear_waiting(self, folder: Path) -> None`;
  - `waiting(self, folder: Path) -> List[WaitingAgent]`.

  The files in the folder keep their names: `state.json`, `state.lock`, `waiting-<pid>.json` and `running/slot-<n>.lock`.

### <a id="k02"></a>K02: Tests: each repository publishes its throttle settings and the stricter value is used

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05), [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/harness/throttle/shared_settings/test_shared_settings_file.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/throttle/shared_settings/test_shared_settings_file.py` fails only on the import of `bootstrap_harness.throttle.shared_settings.shared_settings_file`, the module K05 creates. The test-writer reports that as expected.

**Brief:**

Write `tests/harness/throttle/shared_settings/test_shared_settings_file.py` (new folder, no `__init__.py`), one class `TestSharedSettingsFile`. It tests the settings each repository publishes in the machine's throttle folder, and how they are merged.

Specifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1, 2 and 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Ticket assumption (docs/tickets/T3.21/TICKET.md): two repositories with different `throttle` settings agree on the stricter value. Rule: [TKT-35](docs/harness/rules/tkt-35.md).

Build configs directly with `ThrottleConfig(...)`. Use a `tmp_path` folder and pass `now` explicitly, so no test sleeps. Cases, as sentences:
- `publish` writes `settings/<sha256(repository)[:16]>.json` with `repository`, `seen_at` and the 8 throttle keys. Publishing again replaces the file;
- with nothing published but own, `strictest` equals own;
- with nothing published at all, or no folder, `strictest` equals own and `published` is `[]`;
- two repositories: the running cap and the starts cap are the smallest non-zero value. A 0 (no cap) never wins over a cap, and the result is 0 only when all are 0. `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest. `wait_limit_s`, `max_hold_s` and `poll_s` stay own's. Use `pytest.mark.parametrize` for the field cases;
- an entry whose `seen_at` is older than `own.max_hold_s` is ignored and left in place;
- an unreadable file, a non-object, a missing key, or a bool, string or negative value is skipped with a WARNING (`caplog`) and does not change the result.

Follow `AGENT.md` "Tests": no mocks, sentences as names, typed signatures. The module does not exist yet: the import error of `bootstrap_harness.throttle.shared_settings.shared_settings_file` is the expected collection failure. Report it.

Interface (the tests and the code meet on it): New package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (an empty `__init__.py`) with the module `shared_settings_file.py` (import `bootstrap_harness.throttle.shared_settings.shared_settings_file`). It holds class `SharedSettingsFile` (no base class), standard library only.

- `SUBFOLDER: ClassVar[str] = "settings"`; `KEY_LENGTH: ClassVar[int] = 16`.
- `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `logger` (`self.logger = logger if logger else getLogger(__name__)`).
- `def path(self, folder: Path, repository: str) -> Path`: returns `folder / "settings" / f"{hashlib.sha256(repository.encode('utf-8')).hexdigest()[:16]}.json"`.
- `def publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None`:
  - Makes `folder/settings/` if it is missing.
  - Writes `path(folder, repository)` at once: a temporary file in the same folder, then `os.replace`.
  - The file is the JSON object `{"repository": repository, "seen_at": now if given else time.time(), "throttle": {"max_running": int, "max_starts_per_minute": int, "start_window_s": float, "backoff_first_s": float, "backoff_max_s": float, "wait_limit_s": float, "max_hold_s": float, "poll_s": float}}`.
  - Publishing again for the same repository replaces its file.
  - Raises `OSError` only when the folder cannot be written.
- `def published(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> List[ThrottleConfig]`:
  - Returns the configs of every `folder/settings/*.json` whose `seen_at` is within `own.max_hold_s` of `now` (`now - seen_at <= own.max_hold_s`; `now` defaults to `time.time()`), in file-name order.
  - A file is skipped with a WARNING log and left in place when it cannot be read, is no JSON object, has no number `seen_at`, or has a `throttle` object that misses one of the 8 keys or holds a bool, a non-number or a negative value.
  - A stale file is skipped with a DEBUG log and left in place.
  - A missing folder gives `[]`. Never raises.
- `def strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig`: `own` merged with `published(folder, own, now)`.
  - `max_running` and `max_starts_per_minute` are the smallest non-zero value among own and the published ones (0, no cap, only when all are 0).
  - `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest.
  - `wait_limit_s`, `max_hold_s` and `poll_s` are own's.
  - Returns a config equal to `own` when nothing else is published or the folder is missing. Never raises.
- It uses `ThrottleConfig` of `bootstrap_harness.throttle.models.throttle_config`, unchanged: `@dataclass(frozen=True)` with the fields `max_running: int`, `max_starts_per_minute: int`, `start_window_s: float`, `backoff_first_s: float`, `backoff_max_s: float`, `wait_limit_s: float`, `max_hold_s: float`, `poll_s: float`. All are required, positional in that order.

### <a id="k03"></a>K03: Tests: two repositories of one machine share one throttle, end to end through the hooks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07), [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/harness/throttle/repositories/test_two_repositories.py`
- `tests/harness/throttle/repositories/helpers.py`
- `tests/harness/throttle/repositories/conftest.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/throttle/repositories/test_two_repositories.py` collects the tests with no error. They fail until K04, K05 and K06 land; report that as expected.

**Brief:**

Write `tests/harness/throttle/repositories/test_two_repositories.py`, one class `TestTwoRepositories`, with its helpers in `tests/harness/throttle/repositories/helpers.py` and its fixtures in `tests/harness/throttle/repositories/conftest.py` (new folder, no `__init__.py`).

Specifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1 to 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Rule: [TKT-35](docs/harness/rules/tkt-35.md). Ticket: docs/tickets/T3.21/TICKET.md, acceptance criteria 1 to 7.

Run every hook as Claude Code does, as a process of its own (`python3 .claude/hooks/throttle.py start|stop|signal|status`), with its JSON payload on stdin. Follow `tests/harness/throttle/helpers.py`, which you may import by full path but must not change. Setup:
- Two real git repositories A and B under `tmp_path` (`git init -q`).
- One environment per repository: `os.environ` without `HS_THROTTLE`, `HS_THROTTLE_DIR`, `HS_THROTTLE_SETTINGS` and `HS_HARNESS_LOG_LEVEL`. Set `XDG_STATE_HOME=<tmp_path>/state-home` (and `HOME=<tmp_path>/home`) for both, so that both share `<tmp_path>/state-home/hscaffold/throttle/`. Set `HS_THROTTLE_SETTINGS` to the repository's own `harness.json` holding `{"throttle": {...}}`, with the same short test values as `SETTINGS` of the existing helpers, overridden per test.
- Each payload carries `cwd` set to its repository.
- `status` runs with the repository as its working folder.
- The conftest fixture kills, after each test, every holder named by the slot files of `<shared folder>/running/`.

Cases, as sentences:
1. the two repositories share the cap on agents running: A runs a1 with `max_running=1`, so B's b1 waits. B's `status` shows `⏳ implementer b1 waits ...: 1 of 1 agents running`. Stopping a1 in A lets b1 start (criteria 1 and 5);
2. they share the cap on starts per minute (`max_starts_per_minute=2`, `start_window_s=2`, starts split over A and B, the third waits about the window);
3. a rate-limit answer met in A (`signal` with `error=rate_limit` and `Retry after 2 s.`) holds B's next start about 2 s, then not (criterion 2);
4. an answer without a delay in A holds B for the back-off (`backoff_first_s=1`), and a second answer after the hold doubles it (criterion 2);
5. a running agent of A is never stopped by a rate-limit answer met in B: its holder stays alive (criterion 3);
6. a killed holder (SIGKILL) of A frees its slot, and B starts at once (criterion 4);
7. the stricter settings apply. B has `max_running=1` and A has `max_running=2`. Once B has started and stopped an agent (so its settings are published), A's second agent waits behind A's first, with the reason `1 of 1 agents running`;
8. without a throttle object in either file, no slot file names a holder after starts in both, and a rate-limit answer in A still holds B (criterion 6);
9. the state lives only in the shared folder: `state.json`, `running/` and `settings/` (one file per repository) are there, and neither repository's `.git/erp/locks/throttle` exists.

The existing files of `tests/harness/throttle/` stay as they are (criterion 7). Tests need no docstrings. No mocks.

Interface (the tests and the code meet on it): Changed module `bootstrap_harness.throttle.api_throttle` (`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`), class `ApiThrottle` (no base class):
- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.
  - New attribute `shared` (`SharedSettingsFile`, a new one by default).
  - `config` stays this repository's own settings (`ThrottleConfigFile().read()` by default).
- `wait_to_start(self, root: Path, agent: str, session: int) -> float`: signature and return unchanged.
  - Once the folder is known (`state.location(root)`, `None` means no throttle, as today), it publishes `self.config` with `shared.publish(folder, state.repository_id(root), self.config)`.
  - On every try it decides with `effective = shared.strictest(folder, self.config)`: the starts cap is `effective.max_starts_per_minute` within `effective.start_window_s`; the running cap is `slots.take(folder, effective.max_running, agent, session)`, with no slot taken when `effective.max_running` is 0.
  - The wait reason reads `"<n> of <n> agents running"` with `n = effective.max_running`.
  - `wait_limit_s` and `poll_s` stay `self.config`'s.
  - An `OSError` while publishing is logged at WARNING, and the own config is used.
- `release(self, root: Path, agent_id: str) -> int`: unchanged.
- `record_signal(self, root: Path, error: str, message: str, agent: str = "", delay_s: Optional[float] = None) -> float`: signature unchanged. The back-off uses `shared.strictest(folder, self.config).backoff_first_s` and `.backoff_max_s`.
- ClassVars `SIGNALS`, `DELAY_PATTERNS`, `UNITS_S`, `DELAY_MAX_S` and `WAIT_LOG_S` are unchanged.

Changed module `bootstrap_harness.throttle.throttle_report`, class `ThrottleReport` (no base class):
- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.
- `lines(self, root: Path) -> List[str]`: format unchanged.
  - The caps shown and the window counted are those of `shared.strictest(folder, self.config)`.
  - It publishes nothing and takes no lock.
  - It shows the running agents, the starts and the waiting agents of every repository of the machine.

Used from the other tasks of this ticket:
- `ThrottleStateFile` (`bootstrap_harness.throttle.throttle_state_file`):
  - `machine_folder(self) -> Path`: `$XDG_STATE_HOME/hscaffold/throttle` when `XDG_STATE_HOME` is set and absolute, else `~/.local/state/hscaffold/throttle`.
  - `location(self, root: Path, make: bool = True) -> Optional[Path]`: `HS_THROTTLE_DIR` or a given folder wins; `None` when `root` is in no git repository; else `machine_folder()`.
  - `repository_id(self, root: Path) -> str`: the resolved git common directory, else the resolved root.
- `SharedSettingsFile` (`bootstrap_harness.throttle.shared_settings.shared_settings_file`):
  - `publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None` writes `folder/settings/<sha256(repository)[:16]>.json` as `{"repository", "seen_at", "throttle": {8 keys}}`.
  - `strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig` returns the smallest non-zero `max_running` and `max_starts_per_minute`; the largest `start_window_s`, `backoff_first_s` and `backoff_max_s`; and own's `wait_limit_s`, `max_hold_s` and `poll_s`. Entries older than `own.max_hold_s` are ignored.
- `AgentSlots` (`bootstrap_harness.throttle.agent_slots`): unchanged; `take(self, throttle: Path, count: int, agent: str, session: int) -> bool`.

Observable contract the end-to-end tests drive:
- Hook: `python3 .claude/hooks/throttle.py <start|stop|signal|status>`, with the payload JSON on stdin (`agent_id`, `agent_type`, `cwd`, and `error` and `last_assistant_message` for `signal`). Every hook exits 0 and `start` prints nothing on stdout.
- With `HS_THROTTLE_DIR` unset and `XDG_STATE_HOME=<dir>`, every repository's folder is `<dir>/hscaffold/throttle/`, holding `state.json`, `state.lock`, `running/slot-<n>.lock`, `waiting-<pid>.json` and `settings/<key>.json`. Nothing is written under a repository's `.git/erp/locks/throttle/`.
- `HS_THROTTLE_SETTINGS` names a repository's own JSON file with the `throttle` object. `HS_THROTTLE=0` turns the throttle off.
- The first line of `status` is `🚦 API throttle (TKT-35): 🤖 <running>/<cap or ∞> agents running · ▶️ <n>/<cap or ∞> started in the last <window> s · <hold or ✅ no rate-limit hold>`. Then one line per waiting agent: `⏳ <agent type> <agent id> waits for the API throttle since HH:MM:SS (XmYYs): <reason>`.
- With `HS_THROTTLE_DIR` set, everything behaves as before.

### <a id="k04"></a>K04: The throttle's state lives in one folder of the user's machine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py`

**Done when:** `uv run pytest tests/harness/throttle/test_throttle_state_file.py tests/harness/throttle/test_api_throttle.py tests/harness/throttle/test_throttle_report.py tests/harness/throttle/test_throttle_config_file.py -n 2`, `uv run pytest tests/harness/progress/report/test_progress_report.py -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check .claude/scripts/bootstrap_harness/throttle` reports nothing.

**Brief:**

Change `ThrottleStateFile` in `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py`. Today its default folder is `<git common dir>/erp/locks/throttle/`, which only the checkouts of one repository share. The default becomes one folder of the user's account, shared by every repository of the machine: `$XDG_STATE_HOME/hscaffold/throttle/`, else `~/.local/state/hscaffold/throttle/`.

Also add `repository_id(root)`, the identity a repository publishes its settings under: its resolved git common directory.

`HS_THROTTLE_DIR` and a folder given to the constructor still win, so the existing tests and `tests/harness/progress/report/test_progress_report.py` pass unchanged. A root in no git repository still gives `None`: the throttle stays off there, as before (D47). Update the class docstring's `Attributes:` (the new ClassVars) and its `Notes:` (one folder per machine, no longer per repository).

Specifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criterion 2), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (Linux only). Rule: [TKT-35](docs/harness/rules/tkt-35.md).

Write it to the harness standard of `AGENT.md` (TKT-33): standard library only, a Google docstring on every method, the two banners, lazy logging, `Optional`/`Tuple` from `typing`, no `|` unions. Add no Python file to `throttle/`, which holds 5 of 5.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py` (import `bootstrap_harness.throttle.throttle_state_file`), class `ThrottleStateFile` (no base class). It is changed, and every existing member keeps its signature.

- ClassVars kept: `FOLDER_ENV: ClassVar[str] = "HS_THROTTLE_DIR"`; `SUBFOLDER: ClassVar[str] = "throttle"`; `LOCK: ClassVar[str] = "state.lock"`; `STATE: ClassVar[str] = "state.json"`; `WAITING_PREFIX: ClassVar[str] = "waiting-"`; `WAITING_PATTERN: ClassVar[Pattern[str]]`.
- New ClassVars: `MACHINE_ENV: ClassVar[str] = "XDG_STATE_HOME"`; `MACHINE_FALLBACK: ClassVar[Tuple[str, str]] = (".local", "state")`; `OWNER: ClassVar[str] = "hscaffold"`.
- `__init__(self, folder: Optional[Path] = None, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None`: unchanged. `folder` defaults to `HS_THROTTLE_DIR` when it is set and not empty, else `None`. `repository` is `bootstrap_harness.checks.check_repository.CheckRepository`, with `common_dir(root: Optional[Path] = None) -> Optional[Path]`.
- NEW `def machine_folder(self) -> Path`: `Path(os.environ["XDG_STATE_HOME"]) / "hscaffold" / "throttle"` when `XDG_STATE_HOME` is set, not empty and absolute; else `Path.home() / ".local" / "state" / "hscaffold" / "throttle"` (`Path.home()` reads `HOME`). Makes nothing and never raises.
- CHANGED `def location(self, root: Path, make: bool = True) -> Optional[Path]`:
  - A folder given (constructor argument or `HS_THROTTLE_DIR`) is returned for any root, as today.
  - Otherwise it returns `None`, with a WARNING log, when `root` is in no git repository (`common_dir(root)` is `None`).
  - Else it returns `machine_folder()`: the same folder for every repository and worktree of the machine, never a folder in git's common directory.
  - The folder (parents included) is made only when `make` is `True`. `make=False` makes nothing.
- NEW `def repository_id(self, root: Path) -> str`: `str(common_dir.resolve())` of the checkout's git common directory, so the main checkout, its sub-folders and its worktrees give one id, and two repositories give two ids. It gives `str(root.resolve())` when `root` is in no git repository. Never raises.
- Unchanged:
  - `locked(self, folder: Path) -> Iterator[None]` (context manager);
  - `read(self, folder: Path) -> ThrottleState`;
  - `write(self, folder: Path, state: ThrottleState) -> None`;
  - `mark_waiting(self, folder: Path, agent: str, since: float, reason: str) -> None`;
  - `clear_waiting(self, folder: Path) -> None`;
  - `waiting(self, folder: Path) -> List[WaitingAgent]`.

  The files in the folder keep their names: `state.json`, `state.lock`, `waiting-<pid>.json` and `running/slot-<n>.lock`.

### <a id="k05"></a>K05: SharedSettingsFile: each repository publishes its throttle settings, the stricter value wins

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/throttle/shared_settings/__init__.py`
- `.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`

**Done when:** `uv run pytest tests/harness/throttle/shared_settings -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check .claude/scripts/bootstrap_harness/throttle/shared_settings` reports nothing.

**Brief:**

Create the package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (empty `__init__.py`) and `shared_settings_file.py` with the class `SharedSettingsFile`. It is a new sub-folder because `throttle/` already holds 5 Python files (`AGENT.md`, File shape).

Each repository keeps its settings in the `throttle` object of its own `.claude/harness.json`. To share one throttle, each repository publishes them in the machine's throttle folder (`settings/<key>.json`). `strictest` merges its own settings with those every other repository published recently. Ticket assumption (docs/tickets/T3.21/TICKET.md): where two repositories differ, the stricter value is taken. Settings published longer ago than the reader's `max_hold_s` belong to no live run and are ignored.

Specifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1, 2 and 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (one repository alone gives its own settings back unchanged). Rule: [TKT-35](docs/harness/rules/tkt-35.md).

Write it to the harness standard of `AGENT.md` (TKT-33): standard library only (`hashlib`, `json`, `os`, `time`), `encoding="utf-8"`, a Google docstring on every class and method with `Attributes:`/`Args:`/`Returns:`/`Raises:`, the two banners (helpers first, prefixed `_`), lazy logging at the levels of the table, no `|` unions, no `Any`/`object` (use `JsonTypes` of `bootstrap_harness.models.json_types`), no module-level code. Its methods never raise but where the interface says so: the throttle never blocks the work by its own failure.

Interface (the tests and the code meet on it): New package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (an empty `__init__.py`) with the module `shared_settings_file.py` (import `bootstrap_harness.throttle.shared_settings.shared_settings_file`). It holds class `SharedSettingsFile` (no base class), standard library only.

- `SUBFOLDER: ClassVar[str] = "settings"`; `KEY_LENGTH: ClassVar[int] = 16`.
- `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `logger` (`self.logger = logger if logger else getLogger(__name__)`).
- `def path(self, folder: Path, repository: str) -> Path`: returns `folder / "settings" / f"{hashlib.sha256(repository.encode('utf-8')).hexdigest()[:16]}.json"`.
- `def publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None`:
  - Makes `folder/settings/` if it is missing.
  - Writes `path(folder, repository)` at once: a temporary file in the same folder, then `os.replace`.
  - The file is the JSON object `{"repository": repository, "seen_at": now if given else time.time(), "throttle": {"max_running": int, "max_starts_per_minute": int, "start_window_s": float, "backoff_first_s": float, "backoff_max_s": float, "wait_limit_s": float, "max_hold_s": float, "poll_s": float}}`.
  - Publishing again for the same repository replaces its file.
  - Raises `OSError` only when the folder cannot be written.
- `def published(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> List[ThrottleConfig]`:
  - Returns the configs of every `folder/settings/*.json` whose `seen_at` is within `own.max_hold_s` of `now` (`now - seen_at <= own.max_hold_s`; `now` defaults to `time.time()`), in file-name order.
  - A file is skipped with a WARNING log and left in place when it cannot be read, is no JSON object, has no number `seen_at`, or has a `throttle` object that misses one of the 8 keys or holds a bool, a non-number or a negative value.
  - A stale file is skipped with a DEBUG log and left in place.
  - A missing folder gives `[]`. Never raises.
- `def strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig`: `own` merged with `published(folder, own, now)`.
  - `max_running` and `max_starts_per_minute` are the smallest non-zero value among own and the published ones (0, no cap, only when all are 0).
  - `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest.
  - `wait_limit_s`, `max_hold_s` and `poll_s` are own's.
  - Returns a config equal to `own` when nothing else is published or the folder is missing. Never raises.
- It uses `ThrottleConfig` of `bootstrap_harness.throttle.models.throttle_config`, unchanged: `@dataclass(frozen=True)` with the fields `max_running: int`, `max_starts_per_minute: int`, `start_window_s: float`, `backoff_first_s: float`, `backoff_max_s: float`, `wait_limit_s: float`, `max_hold_s: float`, `poll_s: float`. All are required, positional in that order.

### <a id="k07"></a>K07: TKT-35 rule page, progress-report page and enforcers: one throttle for every repository of the machine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01), [K02](#k02), [K03](#k03) | none |

**Files** (only this task may change them in its wave):

- `docs/harness/rules/tkt-35.md`
- `docs/harness/progress-report.md`
- `.claude/rules/enforcement.json`

**Done when:** `uv run pytest tests/harness/wiring/test_enforcement.py -n 2` passes, and `grep -rn "erp/locks/throttle" docs/harness` prints nothing.

**Brief:**

Update the documentation of the API throttle (TKT-22: a harness fix comes with its rule and its enforcers).

- In `docs/harness/rules/tkt-35.md`:
  - The **Rule:** now says the throttle is shared by every session of every repository of the machine. The slot files, the state, the waiting files and the published settings live in `$XDG_STATE_HOME/hscaffold/throttle/` (else `~/.local/state/hscaffold/throttle/`), no longer in `<git common dir>/erp/locks/throttle/`.
  - Each repository's `throttle` settings of `.claude/harness.json` are published in `settings/`. Where repositories differ, the stricter value applies: the smallest non-zero cap, the longest window and back-off, while `wait_limit_s`, `max_hold_s` and `poll_s` stay each repository's own.
  - A 429 met in one repository holds the new agents of the others.
  - `HS_THROTTLE_DIR` still names another folder.
  - The **Check:** lists the new tests: `tests/harness/throttle/test_throttle_state_file.py`, `tests/harness/throttle/shared_settings/test_shared_settings_file.py` and `tests/harness/throttle/repositories/test_two_repositories.py`.
  - Keep the page's shape (Rule, What it cannot see, Why, Check) and its links.
- In `docs/harness/progress-report.md`, the throttle's folder of the diagram (line 37) and of the table (line 65) becomes the machine folder.
- In `.claude/rules/enforcement.json`, under `TKT-35`, add one `{"kind": "test", "path": ..., "what": ...}` entry for each of the three new test files. Keep the existing entries and the file's formatting.

The code is pinned by the plan:
- the folder is `ThrottleStateFile.machine_folder()`;
- the merge is `SharedSettingsFile.strictest()` in `.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`;
- `ApiThrottle` and `ThrottleReport` use it.

Specifications to link: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Plain British English, no em dash, relative links that resolve. Do not change `docs/specs/` or `.claude/rules/tickets.md`: its TKT-35 line names no folder.

### <a id="k06"></a>K06: ApiThrottle and ThrottleReport draw on the settings of every repository of the machine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K04](#k04), [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/throttle/api_throttle.py`
- `.claude/scripts/bootstrap_harness/throttle/throttle_report.py`
- `.claude/scripts/bootstrap_harness/throttle/commands/throttle_command.py`

**Done when:** `uv run pytest tests/harness/throttle -n 2`, `uv run pytest tests/harness/progress/report/test_progress_report.py -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check .claude/scripts/bootstrap_harness/throttle` reports nothing.

**Brief:**

Wire the shared settings into the throttle. K04 already moved its folder to the machine's, and `ThrottleStateFile.repository_id` exists. K05 created `SharedSettingsFile`.

In `api_throttle.py`, `ApiThrottle` takes a `shared: Optional[SharedSettingsFile]` before its logger. `wait_to_start` publishes this repository's own settings under `state.repository_id(root)`, then decides every try on `shared.strictest(folder, self.config)`: the starts cap and window, the running cap passed to `slots.take`, and the reason text. `record_signal` takes its back-off bounds from the strictest settings. `wait_limit_s` and `poll_s` stay the repository's own, so no agent is held past its own hook's timeout.

In `throttle_report.py`, `ThrottleReport` takes the same `shared` parameter and shows the strictest caps, read only. `AgentSlots` is unchanged. Change `commands/throttle_command.py` only if the wiring needs it: the holder keeps its own `max_hold_s`/`poll_s`.

A running agent is never stopped (criterion 3). Every hook still exits 0. With `HS_THROTTLE_DIR` set, and one repository alone, the behaviour is exactly today's: `tests/harness/throttle/test_api_throttle.py`, `test_throttle_report.py`, `test_throttle_config_file.py` and `tests/harness/progress/report/test_progress_report.py` pass unchanged (criterion 7, D47). Update the docstrings' `Attributes:`, `Args:` and `Notes:`, which today say the throttle is shared by the sessions "on this repository".

Specifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1 to 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Rule: [TKT-35](docs/harness/rules/tkt-35.md).

Harness standard of `AGENT.md` (TKT-33): logger last and stored by the class itself, lazy logs, a WARNING for each degraded path, no `|` unions, no new Python file in `throttle/` (5 of 5).

Interface (the tests and the code meet on it): Changed module `bootstrap_harness.throttle.api_throttle` (`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`), class `ApiThrottle` (no base class):
- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.
  - New attribute `shared` (`SharedSettingsFile`, a new one by default).
  - `config` stays this repository's own settings (`ThrottleConfigFile().read()` by default).
- `wait_to_start(self, root: Path, agent: str, session: int) -> float`: signature and return unchanged.
  - Once the folder is known (`state.location(root)`, `None` means no throttle, as today), it publishes `self.config` with `shared.publish(folder, state.repository_id(root), self.config)`.
  - On every try it decides with `effective = shared.strictest(folder, self.config)`: the starts cap is `effective.max_starts_per_minute` within `effective.start_window_s`; the running cap is `slots.take(folder, effective.max_running, agent, session)`, with no slot taken when `effective.max_running` is 0.
  - The wait reason reads `"<n> of <n> agents running"` with `n = effective.max_running`.
  - `wait_limit_s` and `poll_s` stay `self.config`'s.
  - An `OSError` while publishing is logged at WARNING, and the own config is used.
- `release(self, root: Path, agent_id: str) -> int`: unchanged.
- `record_signal(self, root: Path, error: str, message: str, agent: str = "", delay_s: Optional[float] = None) -> float`: signature unchanged. The back-off uses `shared.strictest(folder, self.config).backoff_first_s` and `.backoff_max_s`.
- ClassVars `SIGNALS`, `DELAY_PATTERNS`, `UNITS_S`, `DELAY_MAX_S` and `WAIT_LOG_S` are unchanged.

Changed module `bootstrap_harness.throttle.throttle_report`, class `ThrottleReport` (no base class):
- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.
- `lines(self, root: Path) -> List[str]`: format unchanged.
  - The caps shown and the window counted are those of `shared.strictest(folder, self.config)`.
  - It publishes nothing and takes no lock.
  - It shows the running agents, the starts and the waiting agents of every repository of the machine.

Used from the other tasks of this ticket:
- `ThrottleStateFile` (`bootstrap_harness.throttle.throttle_state_file`):
  - `machine_folder(self) -> Path`: `$XDG_STATE_HOME/hscaffold/throttle` when `XDG_STATE_HOME` is set and absolute, else `~/.local/state/hscaffold/throttle`.
  - `location(self, root: Path, make: bool = True) -> Optional[Path]`: `HS_THROTTLE_DIR` or a given folder wins; `None` when `root` is in no git repository; else `machine_folder()`.
  - `repository_id(self, root: Path) -> str`: the resolved git common directory, else the resolved root.
- `SharedSettingsFile` (`bootstrap_harness.throttle.shared_settings.shared_settings_file`):
  - `publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None` writes `folder/settings/<sha256(repository)[:16]>.json` as `{"repository", "seen_at", "throttle": {8 keys}}`.
  - `strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig` returns the smallest non-zero `max_running` and `max_starts_per_minute`; the largest `start_window_s`, `backoff_first_s` and `backoff_max_s`; and own's `wait_limit_s`, `max_hold_s` and `poll_s`. Entries older than `own.max_hold_s` are ignored.
- `AgentSlots` (`bootstrap_harness.throttle.agent_slots`): unchanged; `take(self, throttle: Path, count: int, agent: str, session: int) -> bool`.

Observable contract the end-to-end tests drive:
- Hook: `python3 .claude/hooks/throttle.py <start|stop|signal|status>`, with the payload JSON on stdin (`agent_id`, `agent_type`, `cwd`, and `error` and `last_assistant_message` for `signal`). Every hook exits 0 and `start` prints nothing on stdout.
- With `HS_THROTTLE_DIR` unset and `XDG_STATE_HOME=<dir>`, every repository's folder is `<dir>/hscaffold/throttle/`, holding `state.json`, `state.lock`, `running/slot-<n>.lock`, `waiting-<pid>.json` and `settings/<key>.json`. Nothing is written under a repository's `.git/erp/locks/throttle/`.
- `HS_THROTTLE_SETTINGS` names a repository's own JSON file with the `throttle` object. `HS_THROTTLE=0` turns the throttle off.
- The first line of `status` is `🚦 API throttle (TKT-35): 🤖 <running>/<cap or ∞> agents running · ▶️ <n>/<cap or ∞> started in the last <window> s · <hold or ✅ no rate-limit hold>`. Then one line per waiting agent: `⏳ <agent type> <agent id> waits for the API throttle since HH:MM:SS (XmYYs): <reason>`.
- With `HS_THROTTLE_DIR` set, everything behaves as before.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the throttle's folder is one folder of the machine, outside every repository",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/throttle/test_throttle_state_file.py"
    ],
    "brief": "Write `tests/harness/throttle/test_throttle_state_file.py`, one class `TestThrottleStateFile`, for the new default location of the API throttle's shared state. The throttle is shared by every repository of the machine, not by the checkouts of one repository only.\n\nSpecifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criterion 2: lock files under the user's folder, so that runs of several repositories share them), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (behaviour unchanged where nothing says otherwise), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (Linux only). Rule: [TKT-35](docs/harness/rules/tkt-35.md). Ticket: docs/tickets/T3.21/TICKET.md, criteria 1 and 7.\n\nThe tests must never touch the real user's folder. In every test, `monkeypatch.delenv(\"HS_THROTTLE_DIR\", raising=False)` and point `XDG_STATE_HOME` and/or `HOME` into `tmp_path`. Make real git repositories with `subprocess.run([\"git\", \"init\", \"-q\", str(path)], check=True)`. Cases, as sentences:\n- with `XDG_STATE_HOME` set to an absolute folder, `machine_folder()` is `<XDG_STATE_HOME>/hscaffold/throttle`;\n- with `XDG_STATE_HOME` unset, empty or relative, it is `<HOME>/.local/state/hscaffold/throttle`;\n- `machine_folder()` makes nothing;\n- two distinct git repositories give the same `location(root)`, equal to `machine_folder()`. It lies outside both repositories, and nothing is made under either `.git/erp/locks/throttle`;\n- `location(root, make=False)` returns the folder without making it, and `location(root)` makes it;\n- a folder given to the constructor, or through `HS_THROTTLE_DIR`, wins for any root, as today;\n- a root in no git repository gives `None`;\n- `repository_id` gives two different ids for two repositories and the same id for two paths of one repository (its root and a sub-folder). It gives `str(root.resolve())` for a folder in no repository.\n\nFollow `AGENT.md` \"Tests\": no `__init__.py`, test names as sentences, no mocks (`unittest.mock` is not used), typed signatures. `tests/harness/throttle/` holds 4 Python files, so this file makes 5 of 5: add no other file there.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py` (import `bootstrap_harness.throttle.throttle_state_file`), class `ThrottleStateFile` (no base class). It is changed, and every existing member keeps its signature.\n\n- ClassVars kept: `FOLDER_ENV: ClassVar[str] = \"HS_THROTTLE_DIR\"`; `SUBFOLDER: ClassVar[str] = \"throttle\"`; `LOCK: ClassVar[str] = \"state.lock\"`; `STATE: ClassVar[str] = \"state.json\"`; `WAITING_PREFIX: ClassVar[str] = \"waiting-\"`; `WAITING_PATTERN: ClassVar[Pattern[str]]`.\n- New ClassVars: `MACHINE_ENV: ClassVar[str] = \"XDG_STATE_HOME\"`; `MACHINE_FALLBACK: ClassVar[Tuple[str, str]] = (\".local\", \"state\")`; `OWNER: ClassVar[str] = \"hscaffold\"`.\n- `__init__(self, folder: Optional[Path] = None, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None`: unchanged. `folder` defaults to `HS_THROTTLE_DIR` when it is set and not empty, else `None`. `repository` is `bootstrap_harness.checks.check_repository.CheckRepository`, with `common_dir(root: Optional[Path] = None) -> Optional[Path]`.\n- NEW `def machine_folder(self) -> Path`: `Path(os.environ[\"XDG_STATE_HOME\"]) / \"hscaffold\" / \"throttle\"` when `XDG_STATE_HOME` is set, not empty and absolute; else `Path.home() / \".local\" / \"state\" / \"hscaffold\" / \"throttle\"` (`Path.home()` reads `HOME`). Makes nothing and never raises.\n- CHANGED `def location(self, root: Path, make: bool = True) -> Optional[Path]`:\n  - A folder given (constructor argument or `HS_THROTTLE_DIR`) is returned for any root, as today.\n  - Otherwise it returns `None`, with a WARNING log, when `root` is in no git repository (`common_dir(root)` is `None`).\n  - Else it returns `machine_folder()`: the same folder for every repository and worktree of the machine, never a folder in git's common directory.\n  - The folder (parents included) is made only when `make` is `True`. `make=False` makes nothing.\n- NEW `def repository_id(self, root: Path) -> str`: `str(common_dir.resolve())` of the checkout's git common directory, so the main checkout, its sub-folders and its worktrees give one id, and two repositories give two ids. It gives `str(root.resolve())` when `root` is in no git repository. Never raises.\n- Unchanged:\n  - `locked(self, folder: Path) -> Iterator[None]` (context manager);\n  - `read(self, folder: Path) -> ThrottleState`;\n  - `write(self, folder: Path, state: ThrottleState) -> None`;\n  - `mark_waiting(self, folder: Path, agent: str, since: float, reason: str) -> None`;\n  - `clear_waiting(self, folder: Path) -> None`;\n  - `waiting(self, folder: Path) -> List[WaitingAgent]`.\n\n  The files in the folder keep their names: `state.json`, `state.lock`, `waiting-<pid>.json` and `running/slot-<n>.lock`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/throttle/test_throttle_state_file.py` collects the tests with no error. They fail on `machine_folder`/`repository_id` until K04 lands; report that as expected.",
    "interface": "Module `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py` (import `bootstrap_harness.throttle.throttle_state_file`), class `ThrottleStateFile` (no base class). It is changed, and every existing member keeps its signature.\n\n- ClassVars kept: `FOLDER_ENV: ClassVar[str] = \"HS_THROTTLE_DIR\"`; `SUBFOLDER: ClassVar[str] = \"throttle\"`; `LOCK: ClassVar[str] = \"state.lock\"`; `STATE: ClassVar[str] = \"state.json\"`; `WAITING_PREFIX: ClassVar[str] = \"waiting-\"`; `WAITING_PATTERN: ClassVar[Pattern[str]]`.\n- New ClassVars: `MACHINE_ENV: ClassVar[str] = \"XDG_STATE_HOME\"`; `MACHINE_FALLBACK: ClassVar[Tuple[str, str]] = (\".local\", \"state\")`; `OWNER: ClassVar[str] = \"hscaffold\"`.\n- `__init__(self, folder: Optional[Path] = None, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None`: unchanged. `folder` defaults to `HS_THROTTLE_DIR` when it is set and not empty, else `None`. `repository` is `bootstrap_harness.checks.check_repository.CheckRepository`, with `common_dir(root: Optional[Path] = None) -> Optional[Path]`.\n- NEW `def machine_folder(self) -> Path`: `Path(os.environ[\"XDG_STATE_HOME\"]) / \"hscaffold\" / \"throttle\"` when `XDG_STATE_HOME` is set, not empty and absolute; else `Path.home() / \".local\" / \"state\" / \"hscaffold\" / \"throttle\"` (`Path.home()` reads `HOME`). Makes nothing and never raises.\n- CHANGED `def location(self, root: Path, make: bool = True) -> Optional[Path]`:\n  - A folder given (constructor argument or `HS_THROTTLE_DIR`) is returned for any root, as today.\n  - Otherwise it returns `None`, with a WARNING log, when `root` is in no git repository (`common_dir(root)` is `None`).\n  - Else it returns `machine_folder()`: the same folder for every repository and worktree of the machine, never a folder in git's common directory.\n  - The folder (parents included) is made only when `make` is `True`. `make=False` makes nothing.\n- NEW `def repository_id(self, root: Path) -> str`: `str(common_dir.resolve())` of the checkout's git common directory, so the main checkout, its sub-folders and its worktrees give one id, and two repositories give two ids. It gives `str(root.resolve())` when `root` is in no git repository. Never raises.\n- Unchanged:\n  - `locked(self, folder: Path) -> Iterator[None]` (context manager);\n  - `read(self, folder: Path) -> ThrottleState`;\n  - `write(self, folder: Path, state: ThrottleState) -> None`;\n  - `mark_waiting(self, folder: Path, agent: str, since: float, reason: str) -> None`;\n  - `clear_waiting(self, folder: Path) -> None`;\n  - `waiting(self, folder: Path) -> List[WaitingAgent]`.\n\n  The files in the folder keep their names: `state.json`, `state.lock`, `waiting-<pid>.json` and `running/slot-<n>.lock`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: each repository publishes its throttle settings and the stricter value is used",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/throttle/shared_settings/test_shared_settings_file.py"
    ],
    "brief": "Write `tests/harness/throttle/shared_settings/test_shared_settings_file.py` (new folder, no `__init__.py`), one class `TestSharedSettingsFile`. It tests the settings each repository publishes in the machine's throttle folder, and how they are merged.\n\nSpecifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1, 2 and 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Ticket assumption (docs/tickets/T3.21/TICKET.md): two repositories with different `throttle` settings agree on the stricter value. Rule: [TKT-35](docs/harness/rules/tkt-35.md).\n\nBuild configs directly with `ThrottleConfig(...)`. Use a `tmp_path` folder and pass `now` explicitly, so no test sleeps. Cases, as sentences:\n- `publish` writes `settings/<sha256(repository)[:16]>.json` with `repository`, `seen_at` and the 8 throttle keys. Publishing again replaces the file;\n- with nothing published but own, `strictest` equals own;\n- with nothing published at all, or no folder, `strictest` equals own and `published` is `[]`;\n- two repositories: the running cap and the starts cap are the smallest non-zero value. A 0 (no cap) never wins over a cap, and the result is 0 only when all are 0. `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest. `wait_limit_s`, `max_hold_s` and `poll_s` stay own's. Use `pytest.mark.parametrize` for the field cases;\n- an entry whose `seen_at` is older than `own.max_hold_s` is ignored and left in place;\n- an unreadable file, a non-object, a missing key, or a bool, string or negative value is skipped with a WARNING (`caplog`) and does not change the result.\n\nFollow `AGENT.md` \"Tests\": no mocks, sentences as names, typed signatures. The module does not exist yet: the import error of `bootstrap_harness.throttle.shared_settings.shared_settings_file` is the expected collection failure. Report it.\n\nInterface (the tests and the code meet on it): New package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (an empty `__init__.py`) with the module `shared_settings_file.py` (import `bootstrap_harness.throttle.shared_settings.shared_settings_file`). It holds class `SharedSettingsFile` (no base class), standard library only.\n\n- `SUBFOLDER: ClassVar[str] = \"settings\"`; `KEY_LENGTH: ClassVar[int] = 16`.\n- `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `logger` (`self.logger = logger if logger else getLogger(__name__)`).\n- `def path(self, folder: Path, repository: str) -> Path`: returns `folder / \"settings\" / f\"{hashlib.sha256(repository.encode('utf-8')).hexdigest()[:16]}.json\"`.\n- `def publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None`:\n  - Makes `folder/settings/` if it is missing.\n  - Writes `path(folder, repository)` at once: a temporary file in the same folder, then `os.replace`.\n  - The file is the JSON object `{\"repository\": repository, \"seen_at\": now if given else time.time(), \"throttle\": {\"max_running\": int, \"max_starts_per_minute\": int, \"start_window_s\": float, \"backoff_first_s\": float, \"backoff_max_s\": float, \"wait_limit_s\": float, \"max_hold_s\": float, \"poll_s\": float}}`.\n  - Publishing again for the same repository replaces its file.\n  - Raises `OSError` only when the folder cannot be written.\n- `def published(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> List[ThrottleConfig]`:\n  - Returns the configs of every `folder/settings/*.json` whose `seen_at` is within `own.max_hold_s` of `now` (`now - seen_at <= own.max_hold_s`; `now` defaults to `time.time()`), in file-name order.\n  - A file is skipped with a WARNING log and left in place when it cannot be read, is no JSON object, has no number `seen_at`, or has a `throttle` object that misses one of the 8 keys or holds a bool, a non-number or a negative value.\n  - A stale file is skipped with a DEBUG log and left in place.\n  - A missing folder gives `[]`. Never raises.\n- `def strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig`: `own` merged with `published(folder, own, now)`.\n  - `max_running` and `max_starts_per_minute` are the smallest non-zero value among own and the published ones (0, no cap, only when all are 0).\n  - `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest.\n  - `wait_limit_s`, `max_hold_s` and `poll_s` are own's.\n  - Returns a config equal to `own` when nothing else is published or the folder is missing. Never raises.\n- It uses `ThrottleConfig` of `bootstrap_harness.throttle.models.throttle_config`, unchanged: `@dataclass(frozen=True)` with the fields `max_running: int`, `max_starts_per_minute: int`, `start_window_s: float`, `backoff_first_s: float`, `backoff_max_s: float`, `wait_limit_s: float`, `max_hold_s: float`, `poll_s: float`. All are required, positional in that order.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/throttle/shared_settings/test_shared_settings_file.py` fails only on the import of `bootstrap_harness.throttle.shared_settings.shared_settings_file`, the module K05 creates. The test-writer reports that as expected.",
    "interface": "New package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (an empty `__init__.py`) with the module `shared_settings_file.py` (import `bootstrap_harness.throttle.shared_settings.shared_settings_file`). It holds class `SharedSettingsFile` (no base class), standard library only.\n\n- `SUBFOLDER: ClassVar[str] = \"settings\"`; `KEY_LENGTH: ClassVar[int] = 16`.\n- `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `logger` (`self.logger = logger if logger else getLogger(__name__)`).\n- `def path(self, folder: Path, repository: str) -> Path`: returns `folder / \"settings\" / f\"{hashlib.sha256(repository.encode('utf-8')).hexdigest()[:16]}.json\"`.\n- `def publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None`:\n  - Makes `folder/settings/` if it is missing.\n  - Writes `path(folder, repository)` at once: a temporary file in the same folder, then `os.replace`.\n  - The file is the JSON object `{\"repository\": repository, \"seen_at\": now if given else time.time(), \"throttle\": {\"max_running\": int, \"max_starts_per_minute\": int, \"start_window_s\": float, \"backoff_first_s\": float, \"backoff_max_s\": float, \"wait_limit_s\": float, \"max_hold_s\": float, \"poll_s\": float}}`.\n  - Publishing again for the same repository replaces its file.\n  - Raises `OSError` only when the folder cannot be written.\n- `def published(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> List[ThrottleConfig]`:\n  - Returns the configs of every `folder/settings/*.json` whose `seen_at` is within `own.max_hold_s` of `now` (`now - seen_at <= own.max_hold_s`; `now` defaults to `time.time()`), in file-name order.\n  - A file is skipped with a WARNING log and left in place when it cannot be read, is no JSON object, has no number `seen_at`, or has a `throttle` object that misses one of the 8 keys or holds a bool, a non-number or a negative value.\n  - A stale file is skipped with a DEBUG log and left in place.\n  - A missing folder gives `[]`. Never raises.\n- `def strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig`: `own` merged with `published(folder, own, now)`.\n  - `max_running` and `max_starts_per_minute` are the smallest non-zero value among own and the published ones (0, no cap, only when all are 0).\n  - `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest.\n  - `wait_limit_s`, `max_hold_s` and `poll_s` are own's.\n  - Returns a config equal to `own` when nothing else is published or the folder is missing. Never raises.\n- It uses `ThrottleConfig` of `bootstrap_harness.throttle.models.throttle_config`, unchanged: `@dataclass(frozen=True)` with the fields `max_running: int`, `max_starts_per_minute: int`, `start_window_s: float`, `backoff_first_s: float`, `backoff_max_s: float`, `wait_limit_s: float`, `max_hold_s: float`, `poll_s: float`. All are required, positional in that order.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: two repositories of one machine share one throttle, end to end through the hooks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/throttle/repositories/test_two_repositories.py",
      "tests/harness/throttle/repositories/helpers.py",
      "tests/harness/throttle/repositories/conftest.py"
    ],
    "brief": "Write `tests/harness/throttle/repositories/test_two_repositories.py`, one class `TestTwoRepositories`, with its helpers in `tests/harness/throttle/repositories/helpers.py` and its fixtures in `tests/harness/throttle/repositories/conftest.py` (new folder, no `__init__.py`).\n\nSpecifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1 to 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Rule: [TKT-35](docs/harness/rules/tkt-35.md). Ticket: docs/tickets/T3.21/TICKET.md, acceptance criteria 1 to 7.\n\nRun every hook as Claude Code does, as a process of its own (`python3 .claude/hooks/throttle.py start|stop|signal|status`), with its JSON payload on stdin. Follow `tests/harness/throttle/helpers.py`, which you may import by full path but must not change. Setup:\n- Two real git repositories A and B under `tmp_path` (`git init -q`).\n- One environment per repository: `os.environ` without `HS_THROTTLE`, `HS_THROTTLE_DIR`, `HS_THROTTLE_SETTINGS` and `HS_HARNESS_LOG_LEVEL`. Set `XDG_STATE_HOME=<tmp_path>/state-home` (and `HOME=<tmp_path>/home`) for both, so that both share `<tmp_path>/state-home/hscaffold/throttle/`. Set `HS_THROTTLE_SETTINGS` to the repository's own `harness.json` holding `{\"throttle\": {...}}`, with the same short test values as `SETTINGS` of the existing helpers, overridden per test.\n- Each payload carries `cwd` set to its repository.\n- `status` runs with the repository as its working folder.\n- The conftest fixture kills, after each test, every holder named by the slot files of `<shared folder>/running/`.\n\nCases, as sentences:\n1. the two repositories share the cap on agents running: A runs a1 with `max_running=1`, so B's b1 waits. B's `status` shows `⏳ implementer b1 waits ...: 1 of 1 agents running`. Stopping a1 in A lets b1 start (criteria 1 and 5);\n2. they share the cap on starts per minute (`max_starts_per_minute=2`, `start_window_s=2`, starts split over A and B, the third waits about the window);\n3. a rate-limit answer met in A (`signal` with `error=rate_limit` and `Retry after 2 s.`) holds B's next start about 2 s, then not (criterion 2);\n4. an answer without a delay in A holds B for the back-off (`backoff_first_s=1`), and a second answer after the hold doubles it (criterion 2);\n5. a running agent of A is never stopped by a rate-limit answer met in B: its holder stays alive (criterion 3);\n6. a killed holder (SIGKILL) of A frees its slot, and B starts at once (criterion 4);\n7. the stricter settings apply. B has `max_running=1` and A has `max_running=2`. Once B has started and stopped an agent (so its settings are published), A's second agent waits behind A's first, with the reason `1 of 1 agents running`;\n8. without a throttle object in either file, no slot file names a holder after starts in both, and a rate-limit answer in A still holds B (criterion 6);\n9. the state lives only in the shared folder: `state.json`, `running/` and `settings/` (one file per repository) are there, and neither repository's `.git/erp/locks/throttle` exists.\n\nThe existing files of `tests/harness/throttle/` stay as they are (criterion 7). Tests need no docstrings. No mocks.\n\nInterface (the tests and the code meet on it): Changed module `bootstrap_harness.throttle.api_throttle` (`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`), class `ApiThrottle` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n  - New attribute `shared` (`SharedSettingsFile`, a new one by default).\n  - `config` stays this repository's own settings (`ThrottleConfigFile().read()` by default).\n- `wait_to_start(self, root: Path, agent: str, session: int) -> float`: signature and return unchanged.\n  - Once the folder is known (`state.location(root)`, `None` means no throttle, as today), it publishes `self.config` with `shared.publish(folder, state.repository_id(root), self.config)`.\n  - On every try it decides with `effective = shared.strictest(folder, self.config)`: the starts cap is `effective.max_starts_per_minute` within `effective.start_window_s`; the running cap is `slots.take(folder, effective.max_running, agent, session)`, with no slot taken when `effective.max_running` is 0.\n  - The wait reason reads `\"<n> of <n> agents running\"` with `n = effective.max_running`.\n  - `wait_limit_s` and `poll_s` stay `self.config`'s.\n  - An `OSError` while publishing is logged at WARNING, and the own config is used.\n- `release(self, root: Path, agent_id: str) -> int`: unchanged.\n- `record_signal(self, root: Path, error: str, message: str, agent: str = \"\", delay_s: Optional[float] = None) -> float`: signature unchanged. The back-off uses `shared.strictest(folder, self.config).backoff_first_s` and `.backoff_max_s`.\n- ClassVars `SIGNALS`, `DELAY_PATTERNS`, `UNITS_S`, `DELAY_MAX_S` and `WAIT_LOG_S` are unchanged.\n\nChanged module `bootstrap_harness.throttle.throttle_report`, class `ThrottleReport` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n- `lines(self, root: Path) -> List[str]`: format unchanged.\n  - The caps shown and the window counted are those of `shared.strictest(folder, self.config)`.\n  - It publishes nothing and takes no lock.\n  - It shows the running agents, the starts and the waiting agents of every repository of the machine.\n\nUsed from the other tasks of this ticket:\n- `ThrottleStateFile` (`bootstrap_harness.throttle.throttle_state_file`):\n  - `machine_folder(self) -> Path`: `$XDG_STATE_HOME/hscaffold/throttle` when `XDG_STATE_HOME` is set and absolute, else `~/.local/state/hscaffold/throttle`.\n  - `location(self, root: Path, make: bool = True) -> Optional[Path]`: `HS_THROTTLE_DIR` or a given folder wins; `None` when `root` is in no git repository; else `machine_folder()`.\n  - `repository_id(self, root: Path) -> str`: the resolved git common directory, else the resolved root.\n- `SharedSettingsFile` (`bootstrap_harness.throttle.shared_settings.shared_settings_file`):\n  - `publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None` writes `folder/settings/<sha256(repository)[:16]>.json` as `{\"repository\", \"seen_at\", \"throttle\": {8 keys}}`.\n  - `strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig` returns the smallest non-zero `max_running` and `max_starts_per_minute`; the largest `start_window_s`, `backoff_first_s` and `backoff_max_s`; and own's `wait_limit_s`, `max_hold_s` and `poll_s`. Entries older than `own.max_hold_s` are ignored.\n- `AgentSlots` (`bootstrap_harness.throttle.agent_slots`): unchanged; `take(self, throttle: Path, count: int, agent: str, session: int) -> bool`.\n\nObservable contract the end-to-end tests drive:\n- Hook: `python3 .claude/hooks/throttle.py <start|stop|signal|status>`, with the payload JSON on stdin (`agent_id`, `agent_type`, `cwd`, and `error` and `last_assistant_message` for `signal`). Every hook exits 0 and `start` prints nothing on stdout.\n- With `HS_THROTTLE_DIR` unset and `XDG_STATE_HOME=<dir>`, every repository's folder is `<dir>/hscaffold/throttle/`, holding `state.json`, `state.lock`, `running/slot-<n>.lock`, `waiting-<pid>.json` and `settings/<key>.json`. Nothing is written under a repository's `.git/erp/locks/throttle/`.\n- `HS_THROTTLE_SETTINGS` names a repository's own JSON file with the `throttle` object. `HS_THROTTLE=0` turns the throttle off.\n- The first line of `status` is `🚦 API throttle (TKT-35): 🤖 <running>/<cap or ∞> agents running · ▶️ <n>/<cap or ∞> started in the last <window> s · <hold or ✅ no rate-limit hold>`. Then one line per waiting agent: `⏳ <agent type> <agent id> waits for the API throttle since HH:MM:SS (XmYYs): <reason>`.\n- With `HS_THROTTLE_DIR` set, everything behaves as before.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/throttle/repositories/test_two_repositories.py` collects the tests with no error. They fail until K04, K05 and K06 land; report that as expected.",
    "interface": "Changed module `bootstrap_harness.throttle.api_throttle` (`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`), class `ApiThrottle` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n  - New attribute `shared` (`SharedSettingsFile`, a new one by default).\n  - `config` stays this repository's own settings (`ThrottleConfigFile().read()` by default).\n- `wait_to_start(self, root: Path, agent: str, session: int) -> float`: signature and return unchanged.\n  - Once the folder is known (`state.location(root)`, `None` means no throttle, as today), it publishes `self.config` with `shared.publish(folder, state.repository_id(root), self.config)`.\n  - On every try it decides with `effective = shared.strictest(folder, self.config)`: the starts cap is `effective.max_starts_per_minute` within `effective.start_window_s`; the running cap is `slots.take(folder, effective.max_running, agent, session)`, with no slot taken when `effective.max_running` is 0.\n  - The wait reason reads `\"<n> of <n> agents running\"` with `n = effective.max_running`.\n  - `wait_limit_s` and `poll_s` stay `self.config`'s.\n  - An `OSError` while publishing is logged at WARNING, and the own config is used.\n- `release(self, root: Path, agent_id: str) -> int`: unchanged.\n- `record_signal(self, root: Path, error: str, message: str, agent: str = \"\", delay_s: Optional[float] = None) -> float`: signature unchanged. The back-off uses `shared.strictest(folder, self.config).backoff_first_s` and `.backoff_max_s`.\n- ClassVars `SIGNALS`, `DELAY_PATTERNS`, `UNITS_S`, `DELAY_MAX_S` and `WAIT_LOG_S` are unchanged.\n\nChanged module `bootstrap_harness.throttle.throttle_report`, class `ThrottleReport` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n- `lines(self, root: Path) -> List[str]`: format unchanged.\n  - The caps shown and the window counted are those of `shared.strictest(folder, self.config)`.\n  - It publishes nothing and takes no lock.\n  - It shows the running agents, the starts and the waiting agents of every repository of the machine.\n\nUsed from the other tasks of this ticket:\n- `ThrottleStateFile` (`bootstrap_harness.throttle.throttle_state_file`):\n  - `machine_folder(self) -> Path`: `$XDG_STATE_HOME/hscaffold/throttle` when `XDG_STATE_HOME` is set and absolute, else `~/.local/state/hscaffold/throttle`.\n  - `location(self, root: Path, make: bool = True) -> Optional[Path]`: `HS_THROTTLE_DIR` or a given folder wins; `None` when `root` is in no git repository; else `machine_folder()`.\n  - `repository_id(self, root: Path) -> str`: the resolved git common directory, else the resolved root.\n- `SharedSettingsFile` (`bootstrap_harness.throttle.shared_settings.shared_settings_file`):\n  - `publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None` writes `folder/settings/<sha256(repository)[:16]>.json` as `{\"repository\", \"seen_at\", \"throttle\": {8 keys}}`.\n  - `strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig` returns the smallest non-zero `max_running` and `max_starts_per_minute`; the largest `start_window_s`, `backoff_first_s` and `backoff_max_s`; and own's `wait_limit_s`, `max_hold_s` and `poll_s`. Entries older than `own.max_hold_s` are ignored.\n- `AgentSlots` (`bootstrap_harness.throttle.agent_slots`): unchanged; `take(self, throttle: Path, count: int, agent: str, session: int) -> bool`.\n\nObservable contract the end-to-end tests drive:\n- Hook: `python3 .claude/hooks/throttle.py <start|stop|signal|status>`, with the payload JSON on stdin (`agent_id`, `agent_type`, `cwd`, and `error` and `last_assistant_message` for `signal`). Every hook exits 0 and `start` prints nothing on stdout.\n- With `HS_THROTTLE_DIR` unset and `XDG_STATE_HOME=<dir>`, every repository's folder is `<dir>/hscaffold/throttle/`, holding `state.json`, `state.lock`, `running/slot-<n>.lock`, `waiting-<pid>.json` and `settings/<key>.json`. Nothing is written under a repository's `.git/erp/locks/throttle/`.\n- `HS_THROTTLE_SETTINGS` names a repository's own JSON file with the `throttle` object. `HS_THROTTLE=0` turns the throttle off.\n- The first line of `status` is `🚦 API throttle (TKT-35): 🤖 <running>/<cap or ∞> agents running · ▶️ <n>/<cap or ∞> started in the last <window> s · <hold or ✅ no rate-limit hold>`. Then one line per waiting agent: `⏳ <agent type> <agent id> waits for the API throttle since HH:MM:SS (XmYYs): <reason>`.\n- With `HS_THROTTLE_DIR` set, everything behaves as before.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "The throttle's state lives in one folder of the user's machine",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/throttle/throttle_state_file.py"
    ],
    "brief": "Change `ThrottleStateFile` in `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py`. Today its default folder is `<git common dir>/erp/locks/throttle/`, which only the checkouts of one repository share. The default becomes one folder of the user's account, shared by every repository of the machine: `$XDG_STATE_HOME/hscaffold/throttle/`, else `~/.local/state/hscaffold/throttle/`.\n\nAlso add `repository_id(root)`, the identity a repository publishes its settings under: its resolved git common directory.\n\n`HS_THROTTLE_DIR` and a folder given to the constructor still win, so the existing tests and `tests/harness/progress/report/test_progress_report.py` pass unchanged. A root in no git repository still gives `None`: the throttle stays off there, as before (D47). Update the class docstring's `Attributes:` (the new ClassVars) and its `Notes:` (one folder per machine, no longer per repository).\n\nSpecifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criterion 2), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (Linux only). Rule: [TKT-35](docs/harness/rules/tkt-35.md).\n\nWrite it to the harness standard of `AGENT.md` (TKT-33): standard library only, a Google docstring on every method, the two banners, lazy logging, `Optional`/`Tuple` from `typing`, no `|` unions. Add no Python file to `throttle/`, which holds 5 of 5.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py` (import `bootstrap_harness.throttle.throttle_state_file`), class `ThrottleStateFile` (no base class). It is changed, and every existing member keeps its signature.\n\n- ClassVars kept: `FOLDER_ENV: ClassVar[str] = \"HS_THROTTLE_DIR\"`; `SUBFOLDER: ClassVar[str] = \"throttle\"`; `LOCK: ClassVar[str] = \"state.lock\"`; `STATE: ClassVar[str] = \"state.json\"`; `WAITING_PREFIX: ClassVar[str] = \"waiting-\"`; `WAITING_PATTERN: ClassVar[Pattern[str]]`.\n- New ClassVars: `MACHINE_ENV: ClassVar[str] = \"XDG_STATE_HOME\"`; `MACHINE_FALLBACK: ClassVar[Tuple[str, str]] = (\".local\", \"state\")`; `OWNER: ClassVar[str] = \"hscaffold\"`.\n- `__init__(self, folder: Optional[Path] = None, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None`: unchanged. `folder` defaults to `HS_THROTTLE_DIR` when it is set and not empty, else `None`. `repository` is `bootstrap_harness.checks.check_repository.CheckRepository`, with `common_dir(root: Optional[Path] = None) -> Optional[Path]`.\n- NEW `def machine_folder(self) -> Path`: `Path(os.environ[\"XDG_STATE_HOME\"]) / \"hscaffold\" / \"throttle\"` when `XDG_STATE_HOME` is set, not empty and absolute; else `Path.home() / \".local\" / \"state\" / \"hscaffold\" / \"throttle\"` (`Path.home()` reads `HOME`). Makes nothing and never raises.\n- CHANGED `def location(self, root: Path, make: bool = True) -> Optional[Path]`:\n  - A folder given (constructor argument or `HS_THROTTLE_DIR`) is returned for any root, as today.\n  - Otherwise it returns `None`, with a WARNING log, when `root` is in no git repository (`common_dir(root)` is `None`).\n  - Else it returns `machine_folder()`: the same folder for every repository and worktree of the machine, never a folder in git's common directory.\n  - The folder (parents included) is made only when `make` is `True`. `make=False` makes nothing.\n- NEW `def repository_id(self, root: Path) -> str`: `str(common_dir.resolve())` of the checkout's git common directory, so the main checkout, its sub-folders and its worktrees give one id, and two repositories give two ids. It gives `str(root.resolve())` when `root` is in no git repository. Never raises.\n- Unchanged:\n  - `locked(self, folder: Path) -> Iterator[None]` (context manager);\n  - `read(self, folder: Path) -> ThrottleState`;\n  - `write(self, folder: Path, state: ThrottleState) -> None`;\n  - `mark_waiting(self, folder: Path, agent: str, since: float, reason: str) -> None`;\n  - `clear_waiting(self, folder: Path) -> None`;\n  - `waiting(self, folder: Path) -> List[WaitingAgent]`.\n\n  The files in the folder keep their names: `state.json`, `state.lock`, `waiting-<pid>.json` and `running/slot-<n>.lock`.",
    "done_when": "`uv run pytest tests/harness/throttle/test_throttle_state_file.py tests/harness/throttle/test_api_throttle.py tests/harness/throttle/test_throttle_report.py tests/harness/throttle/test_throttle_config_file.py -n 2`, `uv run pytest tests/harness/progress/report/test_progress_report.py -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check .claude/scripts/bootstrap_harness/throttle` reports nothing.",
    "interface": "Module `.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py` (import `bootstrap_harness.throttle.throttle_state_file`), class `ThrottleStateFile` (no base class). It is changed, and every existing member keeps its signature.\n\n- ClassVars kept: `FOLDER_ENV: ClassVar[str] = \"HS_THROTTLE_DIR\"`; `SUBFOLDER: ClassVar[str] = \"throttle\"`; `LOCK: ClassVar[str] = \"state.lock\"`; `STATE: ClassVar[str] = \"state.json\"`; `WAITING_PREFIX: ClassVar[str] = \"waiting-\"`; `WAITING_PATTERN: ClassVar[Pattern[str]]`.\n- New ClassVars: `MACHINE_ENV: ClassVar[str] = \"XDG_STATE_HOME\"`; `MACHINE_FALLBACK: ClassVar[Tuple[str, str]] = (\".local\", \"state\")`; `OWNER: ClassVar[str] = \"hscaffold\"`.\n- `__init__(self, folder: Optional[Path] = None, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None`: unchanged. `folder` defaults to `HS_THROTTLE_DIR` when it is set and not empty, else `None`. `repository` is `bootstrap_harness.checks.check_repository.CheckRepository`, with `common_dir(root: Optional[Path] = None) -> Optional[Path]`.\n- NEW `def machine_folder(self) -> Path`: `Path(os.environ[\"XDG_STATE_HOME\"]) / \"hscaffold\" / \"throttle\"` when `XDG_STATE_HOME` is set, not empty and absolute; else `Path.home() / \".local\" / \"state\" / \"hscaffold\" / \"throttle\"` (`Path.home()` reads `HOME`). Makes nothing and never raises.\n- CHANGED `def location(self, root: Path, make: bool = True) -> Optional[Path]`:\n  - A folder given (constructor argument or `HS_THROTTLE_DIR`) is returned for any root, as today.\n  - Otherwise it returns `None`, with a WARNING log, when `root` is in no git repository (`common_dir(root)` is `None`).\n  - Else it returns `machine_folder()`: the same folder for every repository and worktree of the machine, never a folder in git's common directory.\n  - The folder (parents included) is made only when `make` is `True`. `make=False` makes nothing.\n- NEW `def repository_id(self, root: Path) -> str`: `str(common_dir.resolve())` of the checkout's git common directory, so the main checkout, its sub-folders and its worktrees give one id, and two repositories give two ids. It gives `str(root.resolve())` when `root` is in no git repository. Never raises.\n- Unchanged:\n  - `locked(self, folder: Path) -> Iterator[None]` (context manager);\n  - `read(self, folder: Path) -> ThrottleState`;\n  - `write(self, folder: Path, state: ThrottleState) -> None`;\n  - `mark_waiting(self, folder: Path, agent: str, since: float, reason: str) -> None`;\n  - `clear_waiting(self, folder: Path) -> None`;\n  - `waiting(self, folder: Path) -> List[WaitingAgent]`.\n\n  The files in the folder keep their names: `state.json`, `state.lock`, `waiting-<pid>.json` and `running/slot-<n>.lock`.",
    "wave": 2
  },
  {
    "id": "K05",
    "title": "SharedSettingsFile: each repository publishes its throttle settings, the stricter value wins",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/throttle/shared_settings/__init__.py",
      ".claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py"
    ],
    "brief": "Create the package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (empty `__init__.py`) and `shared_settings_file.py` with the class `SharedSettingsFile`. It is a new sub-folder because `throttle/` already holds 5 Python files (`AGENT.md`, File shape).\n\nEach repository keeps its settings in the `throttle` object of its own `.claude/harness.json`. To share one throttle, each repository publishes them in the machine's throttle folder (`settings/<key>.json`). `strictest` merges its own settings with those every other repository published recently. Ticket assumption (docs/tickets/T3.21/TICKET.md): where two repositories differ, the stricter value is taken. Settings published longer ago than the reader's `max_hold_s` belong to no live run and are ignored.\n\nSpecifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1, 2 and 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (one repository alone gives its own settings back unchanged). Rule: [TKT-35](docs/harness/rules/tkt-35.md).\n\nWrite it to the harness standard of `AGENT.md` (TKT-33): standard library only (`hashlib`, `json`, `os`, `time`), `encoding=\"utf-8\"`, a Google docstring on every class and method with `Attributes:`/`Args:`/`Returns:`/`Raises:`, the two banners (helpers first, prefixed `_`), lazy logging at the levels of the table, no `|` unions, no `Any`/`object` (use `JsonTypes` of `bootstrap_harness.models.json_types`), no module-level code. Its methods never raise but where the interface says so: the throttle never blocks the work by its own failure.\n\nInterface (the tests and the code meet on it): New package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (an empty `__init__.py`) with the module `shared_settings_file.py` (import `bootstrap_harness.throttle.shared_settings.shared_settings_file`). It holds class `SharedSettingsFile` (no base class), standard library only.\n\n- `SUBFOLDER: ClassVar[str] = \"settings\"`; `KEY_LENGTH: ClassVar[int] = 16`.\n- `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `logger` (`self.logger = logger if logger else getLogger(__name__)`).\n- `def path(self, folder: Path, repository: str) -> Path`: returns `folder / \"settings\" / f\"{hashlib.sha256(repository.encode('utf-8')).hexdigest()[:16]}.json\"`.\n- `def publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None`:\n  - Makes `folder/settings/` if it is missing.\n  - Writes `path(folder, repository)` at once: a temporary file in the same folder, then `os.replace`.\n  - The file is the JSON object `{\"repository\": repository, \"seen_at\": now if given else time.time(), \"throttle\": {\"max_running\": int, \"max_starts_per_minute\": int, \"start_window_s\": float, \"backoff_first_s\": float, \"backoff_max_s\": float, \"wait_limit_s\": float, \"max_hold_s\": float, \"poll_s\": float}}`.\n  - Publishing again for the same repository replaces its file.\n  - Raises `OSError` only when the folder cannot be written.\n- `def published(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> List[ThrottleConfig]`:\n  - Returns the configs of every `folder/settings/*.json` whose `seen_at` is within `own.max_hold_s` of `now` (`now - seen_at <= own.max_hold_s`; `now` defaults to `time.time()`), in file-name order.\n  - A file is skipped with a WARNING log and left in place when it cannot be read, is no JSON object, has no number `seen_at`, or has a `throttle` object that misses one of the 8 keys or holds a bool, a non-number or a negative value.\n  - A stale file is skipped with a DEBUG log and left in place.\n  - A missing folder gives `[]`. Never raises.\n- `def strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig`: `own` merged with `published(folder, own, now)`.\n  - `max_running` and `max_starts_per_minute` are the smallest non-zero value among own and the published ones (0, no cap, only when all are 0).\n  - `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest.\n  - `wait_limit_s`, `max_hold_s` and `poll_s` are own's.\n  - Returns a config equal to `own` when nothing else is published or the folder is missing. Never raises.\n- It uses `ThrottleConfig` of `bootstrap_harness.throttle.models.throttle_config`, unchanged: `@dataclass(frozen=True)` with the fields `max_running: int`, `max_starts_per_minute: int`, `start_window_s: float`, `backoff_first_s: float`, `backoff_max_s: float`, `wait_limit_s: float`, `max_hold_s: float`, `poll_s: float`. All are required, positional in that order.",
    "done_when": "`uv run pytest tests/harness/throttle/shared_settings -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check .claude/scripts/bootstrap_harness/throttle/shared_settings` reports nothing.",
    "interface": "New package `.claude/scripts/bootstrap_harness/throttle/shared_settings/` (an empty `__init__.py`) with the module `shared_settings_file.py` (import `bootstrap_harness.throttle.shared_settings.shared_settings_file`). It holds class `SharedSettingsFile` (no base class), standard library only.\n\n- `SUBFOLDER: ClassVar[str] = \"settings\"`; `KEY_LENGTH: ClassVar[int] = 16`.\n- `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `logger` (`self.logger = logger if logger else getLogger(__name__)`).\n- `def path(self, folder: Path, repository: str) -> Path`: returns `folder / \"settings\" / f\"{hashlib.sha256(repository.encode('utf-8')).hexdigest()[:16]}.json\"`.\n- `def publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None`:\n  - Makes `folder/settings/` if it is missing.\n  - Writes `path(folder, repository)` at once: a temporary file in the same folder, then `os.replace`.\n  - The file is the JSON object `{\"repository\": repository, \"seen_at\": now if given else time.time(), \"throttle\": {\"max_running\": int, \"max_starts_per_minute\": int, \"start_window_s\": float, \"backoff_first_s\": float, \"backoff_max_s\": float, \"wait_limit_s\": float, \"max_hold_s\": float, \"poll_s\": float}}`.\n  - Publishing again for the same repository replaces its file.\n  - Raises `OSError` only when the folder cannot be written.\n- `def published(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> List[ThrottleConfig]`:\n  - Returns the configs of every `folder/settings/*.json` whose `seen_at` is within `own.max_hold_s` of `now` (`now - seen_at <= own.max_hold_s`; `now` defaults to `time.time()`), in file-name order.\n  - A file is skipped with a WARNING log and left in place when it cannot be read, is no JSON object, has no number `seen_at`, or has a `throttle` object that misses one of the 8 keys or holds a bool, a non-number or a negative value.\n  - A stale file is skipped with a DEBUG log and left in place.\n  - A missing folder gives `[]`. Never raises.\n- `def strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig`: `own` merged with `published(folder, own, now)`.\n  - `max_running` and `max_starts_per_minute` are the smallest non-zero value among own and the published ones (0, no cap, only when all are 0).\n  - `start_window_s`, `backoff_first_s` and `backoff_max_s` are the largest.\n  - `wait_limit_s`, `max_hold_s` and `poll_s` are own's.\n  - Returns a config equal to `own` when nothing else is published or the folder is missing. Never raises.\n- It uses `ThrottleConfig` of `bootstrap_harness.throttle.models.throttle_config`, unchanged: `@dataclass(frozen=True)` with the fields `max_running: int`, `max_starts_per_minute: int`, `start_window_s: float`, `backoff_first_s: float`, `backoff_max_s: float`, `wait_limit_s: float`, `max_hold_s: float`, `poll_s: float`. All are required, positional in that order.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "TKT-35 rule page, progress-report page and enforcers: one throttle for every repository of the machine",
    "agent": "doc-writer",
    "depends_on": [
      "K01",
      "K02",
      "K03"
    ],
    "files": [
      "docs/harness/rules/tkt-35.md",
      "docs/harness/progress-report.md",
      ".claude/rules/enforcement.json"
    ],
    "brief": "Update the documentation of the API throttle (TKT-22: a harness fix comes with its rule and its enforcers).\n\n- In `docs/harness/rules/tkt-35.md`:\n  - The **Rule:** now says the throttle is shared by every session of every repository of the machine. The slot files, the state, the waiting files and the published settings live in `$XDG_STATE_HOME/hscaffold/throttle/` (else `~/.local/state/hscaffold/throttle/`), no longer in `<git common dir>/erp/locks/throttle/`.\n  - Each repository's `throttle` settings of `.claude/harness.json` are published in `settings/`. Where repositories differ, the stricter value applies: the smallest non-zero cap, the longest window and back-off, while `wait_limit_s`, `max_hold_s` and `poll_s` stay each repository's own.\n  - A 429 met in one repository holds the new agents of the others.\n  - `HS_THROTTLE_DIR` still names another folder.\n  - The **Check:** lists the new tests: `tests/harness/throttle/test_throttle_state_file.py`, `tests/harness/throttle/shared_settings/test_shared_settings_file.py` and `tests/harness/throttle/repositories/test_two_repositories.py`.\n  - Keep the page's shape (Rule, What it cannot see, Why, Check) and its links.\n- In `docs/harness/progress-report.md`, the throttle's folder of the diagram (line 37) and of the table (line 65) becomes the machine folder.\n- In `.claude/rules/enforcement.json`, under `TKT-35`, add one `{\"kind\": \"test\", \"path\": ..., \"what\": ...}` entry for each of the three new test files. Keep the existing entries and the file's formatting.\n\nThe code is pinned by the plan:\n- the folder is `ThrottleStateFile.machine_folder()`;\n- the merge is `SharedSettingsFile.strictest()` in `.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`;\n- `ApiThrottle` and `ThrottleReport` use it.\n\nSpecifications to link: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Plain British English, no em dash, relative links that resolve. Do not change `docs/specs/` or `.claude/rules/tickets.md`: its TKT-35 line names no folder.",
    "done_when": "`uv run pytest tests/harness/wiring/test_enforcement.py -n 2` passes, and `grep -rn \"erp/locks/throttle\" docs/harness` prints nothing.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "ApiThrottle and ThrottleReport draw on the settings of every repository of the machine",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K05"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/throttle/api_throttle.py",
      ".claude/scripts/bootstrap_harness/throttle/throttle_report.py",
      ".claude/scripts/bootstrap_harness/throttle/commands/throttle_command.py"
    ],
    "brief": "Wire the shared settings into the throttle. K04 already moved its folder to the machine's, and `ThrottleStateFile.repository_id` exists. K05 created `SharedSettingsFile`.\n\nIn `api_throttle.py`, `ApiThrottle` takes a `shared: Optional[SharedSettingsFile]` before its logger. `wait_to_start` publishes this repository's own settings under `state.repository_id(root)`, then decides every try on `shared.strictest(folder, self.config)`: the starts cap and window, the running cap passed to `slots.take`, and the reason text. `record_signal` takes its back-off bounds from the strictest settings. `wait_limit_s` and `poll_s` stay the repository's own, so no agent is held past its own hook's timeout.\n\nIn `throttle_report.py`, `ThrottleReport` takes the same `shared` parameter and shows the strictest caps, read only. `AgentSlots` is unchanged. Change `commands/throttle_command.py` only if the wiring needs it: the holder keeps its own `max_hold_s`/`poll_s`.\n\nA running agent is never stopped (criterion 3). Every hook still exits 0. With `HS_THROTTLE_DIR` set, and one repository alone, the behaviour is exactly today's: `tests/harness/throttle/test_api_throttle.py`, `test_throttle_report.py`, `test_throttle_config_file.py` and `tests/harness/progress/report/test_progress_report.py` pass unchanged (criterion 7, D47). Update the docstrings' `Attributes:`, `Args:` and `Notes:`, which today say the throttle is shared by the sessions \"on this repository\".\n\nSpecifications: [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (criteria 1 to 6), [D41](docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D34](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Rule: [TKT-35](docs/harness/rules/tkt-35.md).\n\nHarness standard of `AGENT.md` (TKT-33): logger last and stored by the class itself, lazy logs, a WARNING for each degraded path, no `|` unions, no new Python file in `throttle/` (5 of 5).\n\nInterface (the tests and the code meet on it): Changed module `bootstrap_harness.throttle.api_throttle` (`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`), class `ApiThrottle` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n  - New attribute `shared` (`SharedSettingsFile`, a new one by default).\n  - `config` stays this repository's own settings (`ThrottleConfigFile().read()` by default).\n- `wait_to_start(self, root: Path, agent: str, session: int) -> float`: signature and return unchanged.\n  - Once the folder is known (`state.location(root)`, `None` means no throttle, as today), it publishes `self.config` with `shared.publish(folder, state.repository_id(root), self.config)`.\n  - On every try it decides with `effective = shared.strictest(folder, self.config)`: the starts cap is `effective.max_starts_per_minute` within `effective.start_window_s`; the running cap is `slots.take(folder, effective.max_running, agent, session)`, with no slot taken when `effective.max_running` is 0.\n  - The wait reason reads `\"<n> of <n> agents running\"` with `n = effective.max_running`.\n  - `wait_limit_s` and `poll_s` stay `self.config`'s.\n  - An `OSError` while publishing is logged at WARNING, and the own config is used.\n- `release(self, root: Path, agent_id: str) -> int`: unchanged.\n- `record_signal(self, root: Path, error: str, message: str, agent: str = \"\", delay_s: Optional[float] = None) -> float`: signature unchanged. The back-off uses `shared.strictest(folder, self.config).backoff_first_s` and `.backoff_max_s`.\n- ClassVars `SIGNALS`, `DELAY_PATTERNS`, `UNITS_S`, `DELAY_MAX_S` and `WAIT_LOG_S` are unchanged.\n\nChanged module `bootstrap_harness.throttle.throttle_report`, class `ThrottleReport` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n- `lines(self, root: Path) -> List[str]`: format unchanged.\n  - The caps shown and the window counted are those of `shared.strictest(folder, self.config)`.\n  - It publishes nothing and takes no lock.\n  - It shows the running agents, the starts and the waiting agents of every repository of the machine.\n\nUsed from the other tasks of this ticket:\n- `ThrottleStateFile` (`bootstrap_harness.throttle.throttle_state_file`):\n  - `machine_folder(self) -> Path`: `$XDG_STATE_HOME/hscaffold/throttle` when `XDG_STATE_HOME` is set and absolute, else `~/.local/state/hscaffold/throttle`.\n  - `location(self, root: Path, make: bool = True) -> Optional[Path]`: `HS_THROTTLE_DIR` or a given folder wins; `None` when `root` is in no git repository; else `machine_folder()`.\n  - `repository_id(self, root: Path) -> str`: the resolved git common directory, else the resolved root.\n- `SharedSettingsFile` (`bootstrap_harness.throttle.shared_settings.shared_settings_file`):\n  - `publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None` writes `folder/settings/<sha256(repository)[:16]>.json` as `{\"repository\", \"seen_at\", \"throttle\": {8 keys}}`.\n  - `strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig` returns the smallest non-zero `max_running` and `max_starts_per_minute`; the largest `start_window_s`, `backoff_first_s` and `backoff_max_s`; and own's `wait_limit_s`, `max_hold_s` and `poll_s`. Entries older than `own.max_hold_s` are ignored.\n- `AgentSlots` (`bootstrap_harness.throttle.agent_slots`): unchanged; `take(self, throttle: Path, count: int, agent: str, session: int) -> bool`.\n\nObservable contract the end-to-end tests drive:\n- Hook: `python3 .claude/hooks/throttle.py <start|stop|signal|status>`, with the payload JSON on stdin (`agent_id`, `agent_type`, `cwd`, and `error` and `last_assistant_message` for `signal`). Every hook exits 0 and `start` prints nothing on stdout.\n- With `HS_THROTTLE_DIR` unset and `XDG_STATE_HOME=<dir>`, every repository's folder is `<dir>/hscaffold/throttle/`, holding `state.json`, `state.lock`, `running/slot-<n>.lock`, `waiting-<pid>.json` and `settings/<key>.json`. Nothing is written under a repository's `.git/erp/locks/throttle/`.\n- `HS_THROTTLE_SETTINGS` names a repository's own JSON file with the `throttle` object. `HS_THROTTLE=0` turns the throttle off.\n- The first line of `status` is `🚦 API throttle (TKT-35): 🤖 <running>/<cap or ∞> agents running · ▶️ <n>/<cap or ∞> started in the last <window> s · <hold or ✅ no rate-limit hold>`. Then one line per waiting agent: `⏳ <agent type> <agent id> waits for the API throttle since HH:MM:SS (XmYYs): <reason>`.\n- With `HS_THROTTLE_DIR` set, everything behaves as before.",
    "done_when": "`uv run pytest tests/harness/throttle -n 2`, `uv run pytest tests/harness/progress/report/test_progress_report.py -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check .claude/scripts/bootstrap_harness/throttle` reports nothing.",
    "interface": "Changed module `bootstrap_harness.throttle.api_throttle` (`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`), class `ApiThrottle` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n  - New attribute `shared` (`SharedSettingsFile`, a new one by default).\n  - `config` stays this repository's own settings (`ThrottleConfigFile().read()` by default).\n- `wait_to_start(self, root: Path, agent: str, session: int) -> float`: signature and return unchanged.\n  - Once the folder is known (`state.location(root)`, `None` means no throttle, as today), it publishes `self.config` with `shared.publish(folder, state.repository_id(root), self.config)`.\n  - On every try it decides with `effective = shared.strictest(folder, self.config)`: the starts cap is `effective.max_starts_per_minute` within `effective.start_window_s`; the running cap is `slots.take(folder, effective.max_running, agent, session)`, with no slot taken when `effective.max_running` is 0.\n  - The wait reason reads `\"<n> of <n> agents running\"` with `n = effective.max_running`.\n  - `wait_limit_s` and `poll_s` stay `self.config`'s.\n  - An `OSError` while publishing is logged at WARNING, and the own config is used.\n- `release(self, root: Path, agent_id: str) -> int`: unchanged.\n- `record_signal(self, root: Path, error: str, message: str, agent: str = \"\", delay_s: Optional[float] = None) -> float`: signature unchanged. The back-off uses `shared.strictest(folder, self.config).backoff_first_s` and `.backoff_max_s`.\n- ClassVars `SIGNALS`, `DELAY_PATTERNS`, `UNITS_S`, `DELAY_MAX_S` and `WAIT_LOG_S` are unchanged.\n\nChanged module `bootstrap_harness.throttle.throttle_report`, class `ThrottleReport` (no base class):\n- `__init__(self, config: Optional[ThrottleConfig] = None, state: Optional[ThrottleStateFile] = None, slots: Optional[AgentSlots] = None, shared: Optional[SharedSettingsFile] = None, logger: Optional[Logger] = None) -> None`.\n- `lines(self, root: Path) -> List[str]`: format unchanged.\n  - The caps shown and the window counted are those of `shared.strictest(folder, self.config)`.\n  - It publishes nothing and takes no lock.\n  - It shows the running agents, the starts and the waiting agents of every repository of the machine.\n\nUsed from the other tasks of this ticket:\n- `ThrottleStateFile` (`bootstrap_harness.throttle.throttle_state_file`):\n  - `machine_folder(self) -> Path`: `$XDG_STATE_HOME/hscaffold/throttle` when `XDG_STATE_HOME` is set and absolute, else `~/.local/state/hscaffold/throttle`.\n  - `location(self, root: Path, make: bool = True) -> Optional[Path]`: `HS_THROTTLE_DIR` or a given folder wins; `None` when `root` is in no git repository; else `machine_folder()`.\n  - `repository_id(self, root: Path) -> str`: the resolved git common directory, else the resolved root.\n- `SharedSettingsFile` (`bootstrap_harness.throttle.shared_settings.shared_settings_file`):\n  - `publish(self, folder: Path, repository: str, config: ThrottleConfig, now: Optional[float] = None) -> None` writes `folder/settings/<sha256(repository)[:16]>.json` as `{\"repository\", \"seen_at\", \"throttle\": {8 keys}}`.\n  - `strictest(self, folder: Path, own: ThrottleConfig, now: Optional[float] = None) -> ThrottleConfig` returns the smallest non-zero `max_running` and `max_starts_per_minute`; the largest `start_window_s`, `backoff_first_s` and `backoff_max_s`; and own's `wait_limit_s`, `max_hold_s` and `poll_s`. Entries older than `own.max_hold_s` are ignored.\n- `AgentSlots` (`bootstrap_harness.throttle.agent_slots`): unchanged; `take(self, throttle: Path, count: int, agent: str, session: int) -> bool`.\n\nObservable contract the end-to-end tests drive:\n- Hook: `python3 .claude/hooks/throttle.py <start|stop|signal|status>`, with the payload JSON on stdin (`agent_id`, `agent_type`, `cwd`, and `error` and `last_assistant_message` for `signal`). Every hook exits 0 and `start` prints nothing on stdout.\n- With `HS_THROTTLE_DIR` unset and `XDG_STATE_HOME=<dir>`, every repository's folder is `<dir>/hscaffold/throttle/`, holding `state.json`, `state.lock`, `running/slot-<n>.lock`, `waiting-<pid>.json` and `settings/<key>.json`. Nothing is written under a repository's `.git/erp/locks/throttle/`.\n- `HS_THROTTLE_SETTINGS` names a repository's own JSON file with the `throttle` object. `HS_THROTTLE=0` turns the throttle off.\n- The first line of `status` is `🚦 API throttle (TKT-35): 🤖 <running>/<cap or ∞> agents running · ▶️ <n>/<cap or ∞> started in the last <window> s · <hold or ✅ no rate-limit hold>`. Then one line per waiting agent: `⏳ <agent type> <agent id> waits for the API throttle since HH:MM:SS (XmYYs): <reason>`.\n- With `HS_THROTTLE_DIR` set, everything behaves as before.",
    "wave": 3
  }
]
```

</details>
