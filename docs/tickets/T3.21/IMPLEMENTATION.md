# 🎫 T3.21: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Two repositories share one credit state, one count of agents and one 429 hold, and one repository alone throttles as before (acceptance criteria of [TICKET.md](TICKET.md), D47).
- The throttle never blocks the work because of its own failure, and no running agent is stopped ([`docs/harness/rules/tkt-35.md`](../../../docs/harness/rules/tkt-35.md)).
- Linux and the bootstrap harness only (D34, D41).
- A fact the specifications do not state gets the most conservative option (TKT-8).
- `throttle/` already holds five Python files, and AGENT.md allows no more.
- The existing tests of `tests/harness/throttle/` pass unchanged.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the shared state lives | A per-user folder, `$XDG_STATE_HOME/hscaffold/throttle/` (else `~/.local/state/...`), outside every repository | Each repository's git common directory (the old place) | State of other tools' folders is not touched; the old git folder is left in place and its holders end with their session or `max_hold_s`. |
| [📜 D2](#d2) | How differing settings are reconciled | The stricter value wins field by field; `wait_limit_s`, `max_hold_s` and `poll_s` stay the repository's own | Last writer wins, or the first repository's settings | Safety over throughput when settings differ. |
| [📜 D3](#d3) | How a repository's settings reach the others | Each repository publishes `settings/<sha256(repository)[:16]>.json`, by a temporary file then a rename, ignored when older than the reader's `max_hold_s` | Reading each repository's [`.claude/harness.json`](../../../.claude/harness.json) directly | One extra small file per repository. |
| [📜 D4](#d4) | What identifies a repository | The resolved git common directory, falling back to the resolved root outside git; it never raises | The checkout path, or raising outside git | Two clones are two repositories. |
| [📜 D5](#d5) | Whether `location()` caches the folder | It no longer stores the computed folder in `self.folder` | Keep caching as before | A small repeated read. |
| [📜 D6](#d6) | How `ApiThrottle` holds the effective settings | Merged on every try under the lock and passed as a parameter to `_hold_reason`, `_take` and `_record_start`; the give-up path recounts with a fresh merge | Store them on `self`, or recompute inside each helper | Longer signatures for consistent decisions. |
| [📜 D7](#d7) | A failure to publish | A private `_publish` catches `OSError` and logs a WARNING; the repository's own settings are used | Let the `OSError` propagate, or an inline try/except in `wait_to_start` | Other repositories may not see this one's settings while it cannot publish. |
| [📜 D8](#d8) | How published files are validated and merged | Small private helpers `_read`, `_config`, `_number` and `_float` skip bad files with a WARNING; `_smallest` is the minimum of non-zero caps | One long `published()`, raising on bad files, or `min()` over all values | More helpers for a throttle that cannot fail. |
| [📜 D9](#d9) | How the rule page states the change (TKT-35) | Bullets in the Rule name the machine folder and the merge with their code names, and the sentence on the old git folder is dropped | The merge described only in prose under Check, or without code names; a migration note | A rename needs a page edit. |
| [📜 D10](#d10) | How the tests are built | An autouse fixture sets HOME and XDG_STATE_HOME into `tmp_path` and clears `HS_THROTTLE_DIR`; parametrized fallback and merge cases; two-repository tests as real processes with their own helpers and conftest | A monkeypatch per test, a `conftest.py` fixture, one test per case, or the existing `helpers.py` | Compact tests over descriptive ids. |

## <a id="d1"></a>📜 D1: Where the shared state lives

**Chosen:** A per-user folder, `$XDG_STATE_HOME/hscaffold/throttle/` (else `~/.local/state/...`), outside every repository · **Where:** [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py:113-121`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L113-L121) · **Source:** PLAN.md, ticket assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | REQ-T06-09 says 'under the user's folder', and one folder is the only way for repositories to see one count. Private to the OS account, so nothing crosses accounts. | a root outside git needs its own check to keep the throttle off there. |
| Each repository's git common directory (the old place) | no change to the existing layout. | It cannot be shared between repositories, which is the ticket's point. |

**Trade-off:** State of other tools' folders is not touched; the old git folder is left in place and its holders end with their session or `max_hold_s`.

**Revisit when:** when the engine's own orchestrator replaces the bootstrap harness (D34).

## <a id="d2"></a>📜 D2: How differing settings are reconciled

**Chosen:** The stricter value wins field by field; `wait_limit_s`, `max_hold_s` and `poll_s` stay the repository's own · **Where:** [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py:222-244`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L222-L244) · **Source:** PLAN.md, ticket assumption, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | the specifications do not say how two repositories agree, so the most conservative option applies (TKT-8). A repository alone gets its own settings back (D47). Own wait and hold bounds keep each wait below its hook's 1,800 s timeout. | a repository with a higher cap cannot use it while another is active. |
| Last writer wins, or the first repository's settings | simpler to write. | One repository could loosen another's cap, against the conservative reading. |

**Trade-off:** Safety over throughput when settings differ.

**Revisit when:** when the specifications give a rule for conflicting settings.

## <a id="d3"></a>📜 D3: How a repository's settings reach the others

**Chosen:** Each repository publishes `settings/<sha256(repository)[:16]>.json`, by a temporary file then a rename, ignored when older than the reader's `max_hold_s` · **Where:** [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py:154-220`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L154-L220) · **Source:** PLAN.md, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | no reader needs another repository's path or rights, a rename keeps each file whole, and a dead repository's settings expire. | a few small files are read at every poll, and a `seen_at` in the future stays recent (follow-up). |
| Reading each repository's [`.claude/harness.json`](../../../.claude/harness.json) directly | no copy of the settings. | The throttle does not know where the other repositories are. |

**Trade-off:** One extra small file per repository.

**Revisit when:** when the number of repositories makes the read cost visible.

## <a id="d4"></a>📜 D4: What identifies a repository

**Chosen:** The resolved git common directory, falling back to the resolved root outside git; it never raises · **Where:** [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py:124-134`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L124-L134) · **Source:** PLAN.md, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | the main checkout and its worktrees are one repository (as the plan states), and the id stays stable and unique per path. | two clones of one project count as two repositories. |
| The checkout path, or raising outside git | trivial to compute. | A worktree would count as a second repository, and raising would break the 'never raises' brief. |

**Trade-off:** Two clones are two repositories.

**Revisit when:** if clones of one project should count as one.

## <a id="d5"></a>📜 D5: Whether `location()` caches the folder

**Chosen:** It no longer stores the computed folder in `self.folder` · **Where:** [`.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py:136-154`](../../../.claude/scripts/bootstrap_harness/throttle/throttle_state_file.py#L136-L154) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | a later root outside git still returns `None`, as the 'None outside a repository' rule says. The holder receives the folder through `--folder`, so no cache is needed. | one more environment read per call. |
| Keep caching as before | fewer reads. | A cached folder would be returned for a non-git root. |

**Trade-off:** A small repeated read.

**Revisit when:** if profiling shows the read matters.

## <a id="d6"></a>📜 D6: How `ApiThrottle` holds the effective settings

**Chosen:** Merged on every try under the lock and passed as a parameter to `_hold_reason`, `_take` and `_record_start`; the give-up path recounts with a fresh merge · **Where:** [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:184-233`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L184-L233) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | the helpers keep no mutable state and each try decides on one snapshot; a change published by another repository applies at the next poll. | longer signatures, and a few small JSON reads every `poll_s` (2 s, judged cheap by the reviewer). |
| Store them on `self`, or recompute inside each helper | shorter signatures. | State on `self` could mix two snapshots in one try, and recomputing reads files more often. |

**Trade-off:** Longer signatures for consistent decisions.

**Revisit when:** if `poll_s` is lowered a lot.

## <a id="d7"></a>📜 D7: A failure to publish

**Chosen:** A private `_publish` catches `OSError` and logs a WARNING; the repository's own settings are used · **Where:** [`.claude/scripts/bootstrap_harness/throttle/api_throttle.py:154-164`](../../../.claude/scripts/bootstrap_harness/throttle/api_throttle.py#L154-L164) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | the throttle never blocks the work because of its own failure, and `wait_to_start` stays short. | no test covers this path yet (follow-up). |
| Let the `OSError` propagate, or an inline try/except in `wait_to_start` | a failure is visible at once. | It would block agents on a read-only settings folder. |

**Trade-off:** Other repositories may not see this one's settings while it cannot publish.

**Revisit when:** when a test of the path exists or the failure is seen in use.

## <a id="d8"></a>📜 D8: How published files are validated and merged

**Chosen:** Small private helpers `_read`, `_config`, `_number` and `_float` skip bad files with a WARNING; `_smallest` is the minimum of non-zero caps · **Where:** [`.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py:48-140`](../../../.claude/scripts/bootstrap_harness/throttle/shared_settings/shared_settings_file.py#L48-L140) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | each helper is simple, the throttle never blocks on a bad file, and 0 keeps its meaning of 'no cap'. | more private methods. |
| One long `published()`, raising on bad files, or `min()` over all values | fewer methods. | Raising would block every repository because of one file, and `min()` would let 0 win over a cap. |

**Trade-off:** More helpers for a throttle that cannot fail.

**Revisit when:** if the published format gains a version.

## <a id="d9"></a>📜 D9: How the rule page states the change (TKT-35)

**Chosen:** Bullets in the Rule name the machine folder and the merge with their code names, and the sentence on the old git folder is dropped · **Where:** [`docs/harness/rules/tkt-35.md:21-26`](../../../docs/harness/rules/tkt-35.md#L21-L26) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | the names let a reader find the code. | the page is tied to class names that could change. |
| The merge described only in prose under Check, or without code names; a migration note | a migration note reads clearly. | The done-when check forbids the old path anywhere in `docs/harness`. |

**Trade-off:** A rename needs a page edit.

**Revisit when:** when the engine replaces the bootstrap harness.

## <a id="d10"></a>📜 D10: How the tests are built

**Chosen:** An autouse fixture sets HOME and XDG_STATE_HOME into `tmp_path` and clears `HS_THROTTLE_DIR`; parametrized fallback and merge cases; two-repository tests as real processes with their own helpers and conftest · **Where:** [`tests/harness/throttle/test_throttle_state_file.py:17`](../../../tests/harness/throttle/test_throttle_state_file.py#L17) · **Source:** K01, K02, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | every test is guarded from the real user's folder; the folder already holds its five-file limit; the existing helpers fix the folder to `<base>/state`, take no cwd, and `kill_holders` reads `<base>/state/running`. Bad-value cases build the file directly so they do not depend on `publish()`, and in case 1 only A's published cap makes `b1` wait. | a failing parametrized id is less descriptive, and helpers are partly rewritten. |
| A monkeypatch per test, a `conftest.py` fixture, one test per case, or the existing `helpers.py` | more descriptive case names. | Repeats code and risks a test touching the real folder. |

**Trade-off:** Compact tests over descriptive ids.

**Revisit when:** if the throttle test helpers are merged into one module.

## 🧐 Assumptions behind the choices

- The shared state lives in the user's account folder, and the stricter value wins: supports [D1](#d1) and [D2](#d2).
- A relative or blank `XDG_STATE_HOME` is ignored: supports [D1](#d1).
- A negative `seen_at` is just stale, and `published()` keeps the `<= max_hold_s` boundary: supports [D3](#d3).
- `location()` keeps no cache, since the holder receives `--folder`: supports [D5](#d5).
- The throttle's own failure never blocks work: supports [D7](#d7).
- A settings file without a throttle object gives unlimited defaults: supports [D8](#d8).
- HOME and XDG_STATE_HOME point into `tmp_path`, outside any repository: supports [D10](#d10).
