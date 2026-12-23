# 🎫 T3.21: Credit check shared by the repositories of the machine

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Every repository of one user account now draws on one throttle: one count of running agents, one start window and one rate-limit hold.
- A 429 met in one repository holds the next agent starts of the other repositories, and no running agent is stopped.
- Each repository publishes its own throttle settings, and where they differ the stricter value applies.
- One repository alone throttles as before, and `HS_THROTTLE_DIR` still names another folder.

## 🏗️ How it works

1. **Folder:** `machine_folder()` returns `$XDG_STATE_HOME/hscaffold/throttle` when the variable is absolute, else `~/.local/state/hscaffold/throttle`, in [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py:113-121`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L113-L121).
2. **Location:** `location()` returns the constructor's folder, `HS_THROTTLE_DIR`, or the machine folder, and `None` outside a git repository. It no longer caches the folder, in [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py:136-154`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L136-L154).
3. **Identity:** `repository_id()` is the resolved git common directory, so a checkout and its worktrees are one repository, in [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py:124-134`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L124-L134).
4. **Publish:** at each agent start `wait_to_start` publishes the repository's settings through `_publish`, which only warns on an `OSError`, in [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:154-164`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L154-L164) and [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:184-202`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L184-L202). `publish()` writes `settings/<sha256(repository)[:16]>.json` by a temporary file then a rename, in [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py:154-185`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L154-L185).
5. **Merge:** on every try, under the lock, `strictest()` merges the own settings with the recent published ones: smallest non-zero cap (`_smallest`), longest window and back-off, own `wait_limit_s`, `max_hold_s` and `poll_s`, in [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py:222-244`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L222-L244) and [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py:72-82`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L72-L82). `published()` skips stale (older than the reader's `max_hold_s`) and invalid files with a WARNING, in [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py:187-220`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L187-L220).
6. **Decide:** the loop counts starts in the effective window, gives the effective settings to `_hold_reason`, `_take` and `_record_start`, and gives up after the repository's own `wait_limit_s`, in [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:184-233`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L184-L233).
7. **429:** `record_signal` merges the same way and writes the hold into the machine folder, so every repository sees it, in [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:250-262`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L250-L262).
8. **Report:** `ThrottleReport.lines` reads the machine folder without making it and shows the merged caps, in [`.claude/scripts/bootstrap_harness/throttle/throttle_report.py:93-116`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L93-L116).

```mermaid
flowchart LR
  A[Repository A hook] -->|publish| S[settings/key.json]
  B[Repository B hook] -->|publish| S
  A --> M[machine folder: state.json, running/, waiting]
  B --> M
  S -->|strictest| M
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.claude/rules/enforcement.json`](../../../.claude/rules/enforcement.json) | Modified | [1683-1697](../../../.claude/rules/enforcement.json#L1683) | +15 | −0 |
| [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py) | Modified | [15](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L15), [21](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L21), [29-30](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L29), [40-42](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L40), [67](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L67), [73](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L73), [76](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L76), [82](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L82), [110-112](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L110), [119](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L119), [128](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L128), [130](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L130), [133](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L133), [140](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L140), [145](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L145), [149](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L149), [154-166](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L154), [172](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L172), [176](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L176), [198](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L198) … and 7 more | +47 | −19 |
| [`.claude/scripts/bootstrap_harness/throttle/shared_settings/__init__.py`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/__init__.py) | Added | ➖ | +0 | −0 |
| [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py) | Added | [1-245](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L1) | +245 | −0 |
| [`.claude/scripts/bootstrap_harness/throttle/throttle_report.py`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py) | Modified | [13](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L13), [23-24](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L23), [26](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L26), [32-33](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L32), [44](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L44), [50](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L50), [53](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L53), [60](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L60), [108](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L108), [110-112](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L110), [114-116](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L114) | +17 | −9 |
| [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py) | Modified | [12](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L12), [26-29](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L26), [39-41](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L39), [52-54](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L52), [67](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L67), [113-135](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L113), [148](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L148), [151](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L151), [removed after 153](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L153) | +37 | −10 |
| [`docs/harness/progress-report.md`](../../../docs/harness/progress-report.md) | Modified | [37](../../../docs/harness/progress-report.md#L37), [65](../../../docs/harness/progress-report.md#L65) | +2 | −2 |
| [`docs/harness/rules/tkt-35.md`](../../../docs/harness/rules/tkt-35.md) | Modified | [9](../../../docs/harness/rules/tkt-35.md#L9), [15](../../../docs/harness/rules/tkt-35.md#L15), [21-26](../../../docs/harness/rules/tkt-35.md#L21), [33-34](../../../docs/harness/rules/tkt-35.md#L33), [44-45](../../../docs/harness/rules/tkt-35.md#L44), [67-69](../../../docs/harness/rules/tkt-35.md#L67) | +15 | −4 |
| [`tests/harness/throttle/repositories/conftest.py`](../../../tests/harness/throttle/repositories/conftest.py) | Added | [1-24](../../../tests/harness/throttle/repositories/conftest.py#L1) | +24 | −0 |
| [`tests/harness/throttle/repositories/helpers.py`](../../../tests/harness/throttle/repositories/helpers.py) | Added | [1-137](../../../tests/harness/throttle/repositories/helpers.py#L1) | +137 | −0 |
| [`tests/harness/throttle/repositories/test_two_repositories.py`](../../../tests/harness/throttle/repositories/test_two_repositories.py) | Added | [1-127](../../../tests/harness/throttle/repositories/test_two_repositories.py#L1) | +127 | −0 |
| [`tests/harness/throttle/shared_settings/test_shared_settings_file.py`](../../../tests/harness/throttle/shared_settings/test_shared_settings_file.py) | Added | [1-177](../../../tests/harness/throttle/shared_settings/test_shared_settings_file.py#L1) | +177 | −0 |
| [`tests/harness/throttle/test_throttle_state_file.py`](../../../tests/harness/throttle/test_throttle_state_file.py) | Added | [1-101](../../../tests/harness/throttle/test_throttle_state_file.py#L1) | +101 | −0 |
| **13 files** | | | **+944** | **−44** |
<!-- /changes -->

- [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py:113-154`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L113-L154): the machine folder, the repository identity and a `location()` without a cache, so state leaves each repository's git folder.
- [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py) and its [`__init__.py`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/__init__.py): new `SharedSettingsFile` (publish, published, strictest), in a sub-package because `throttle/` already holds five Python files.
- [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:110-233`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L110-L233) and [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:250-262`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L250-L262): the effective settings are read each try and passed to the private helpers; `_publish` is new.
- [`.claude/scripts/bootstrap_harness/throttle/throttle_report.py:93-116`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_report.py#L93-L116): the report merges the settings and shows every repository's agents.
- [`docs/harness/rules/tkt-35.md`](../../../docs/harness/rules/tkt-35.md), lines [`21-26`](../../../docs/harness/rules/tkt-35.md#L21-L26), [`docs/harness/progress-report.md`](../../../docs/harness/progress-report.md) and [`.claude/rules/enforcement.json`](../../../.claude/rules/enforcement.json), lines [`1683-1697`](../../../.claude/rules/enforcement.json#L1683-L1697): the rule, the report page and the three new enforcing tests.
- [`tests/harness/throttle/test_throttle_state_file.py`](../../../tests/harness/throttle/test_throttle_state_file.py): the folder, the fallbacks and the identity.
- [`tests/harness/throttle/shared_settings/test_shared_settings_file.py`](../../../tests/harness/throttle/shared_settings/test_shared_settings_file.py): the merge, stale and bad files.
- [`tests/harness/throttle/repositories/test_two_repositories.py`](../../../tests/harness/throttle/repositories/test_two_repositories.py) with its [`helpers.py`](../../../tests/harness/throttle/repositories/helpers.py) and [`conftest.py`](../../../tests/harness/throttle/repositories/conftest.py): two real git repositories run through the hook as processes, covering criteria 1 to 7.

## 🧪 How to test it

```bash
uv run pytest tests/harness/throttle -n 2
uv run pytest tests/harness/progress -n 2
uv run pytest tests/conventions -n 2
```

## 🧾 Evidence

- [Harness tests](tests-evidences/pytest-harness.txt): 3347 passed.
- [Conventions](tests-evidences/pytest-conventions.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): passing on the ticket's files.
- [Onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- The shared state lives in a folder of the user's account outside any repository, which matches REQ-T06-09 and shares nothing across accounts.
- Settings stay in each repository's [`.claude/harness.json`](../../../.claude/harness.json), and the stricter value wins.
- REQ-T06-09 is read for the bootstrap harness only, on Linux (D34, D41).
- Test isolation: HOME and XDG_STATE_HOME point into `tmp_path`, and `tmp_path` is outside any git repository.
- `published()` includes the repository's own file, which is harmless since min and max are idempotent; the age boundary `<= max_hold_s` is kept.
- A relative or blank `XDG_STATE_HOME` is ignored; a negative `seen_at` is just stale; an int setting published as a float is truncated.
- A settings file without a throttle object gives unlimited defaults (criterion 6).
- The old git-folder throttle is neither migrated nor removed: its holders end with their session or `max_hold_s`.
- The SpecFolder conventions failure belongs to another open ticket.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py), [`.claude/scripts/bootstrap_harness/throttle/agent_slots.py`](../../../.claude/scripts/bootstrap_harness/throttle/agent_slots.py), [`tests/harness/throttle/repositories/test_two_repositories.py`](../../../tests/harness/throttle/repositories/test_two_repositories.py) | When the merged `max_running` shrinks while another repository's agents hold higher-numbered slots, `AgentSlots.claim` only tries `slot-1` to `slot-<cap>`, so a free `slot-1` lets a new agent start past the cap until the others finish. Compare `len(slots.running(folder))` with the effective cap before taking a slot, and add a test with differing caps. |
| [`tests/harness/progress/report/helpers.py`](../../../tests/harness/progress/report/helpers.py) | Other progress-report tests read the real `~/.local/state/hscaffold/throttle/`. Point `XDG_STATE_HOME` or `HS_THROTTLE_DIR` into `tmp_path` in `a_repository`. |
| [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py), [`tests/harness/throttle/shared_settings/test_shared_settings_file.py`](../../../tests/harness/throttle/shared_settings/test_shared_settings_file.py) | A future `seen_at` stays recent forever. Skip or clamp it, and test it. |
| [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py) | The `FOLDER_ENV` attribute still says "in place of git's": say "in place of the machine folder". |
| [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py), [`tests/harness/throttle/test_api_throttle.py`](../../../tests/harness/throttle/test_api_throttle.py) | No test covers the `_publish` OSError path (read-only `settings/`). |
| [`docs/harness/rules/tkt-35.md`](../../../docs/harness/rules/tkt-35.md), [`tests/harness/throttle/test_throttle_state_file.py`](../../../tests/harness/throttle/test_throttle_state_file.py) | Wrap the long Check line, and annotate the parametrized `value` as `Optional[str]`. |
