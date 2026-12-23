# 🎫 T4.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A missing or refused token gives an error that names the credential and never its value (TICKET.md criterion 6, REQ-T08-03).
- The doctor reports the token's scopes against the needed ones, and a scope that cannot be read is reported as not read (criterion 7, REQ-T08-05 criterion 4).
- `hscaffold doctor` must keep working offline, as it did before this ticket (review round 2).
- Every layer follows AGENT.md: one class per file, no logger passed to a class, and an adapter imports no other adapter.
- The generated project's own health check must not need a secret or the network (K12).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the doctor shows a Git host failure that is not a refused credential | One INFO `not read` line from the base `SEGitHostError` | WARN status, or one catch per sibling error | Less visible than a WARN, but the exit code is unchanged |
| [📜 D2](#d2) | How to test the unreachable host | A new `unreachable` scenario in `StandInHost` | A separate stand-in class | The outcome type widens to `SEGitHostError` |
| [📜 D3](#d3) | How the e2e healthy-project test avoids a token | Generate with `git_host="plain"` | A fake token and the replay server, or a doctor that ignores a missing credential | The test no longer covers the credential check |
| [📜 D4](#d4) | Where the mapping of GitHub bodies lives | A `GitHubAnswer` class beside the client | Inline in the adapter | Three classes and more files |

## <a id="d1"></a>📜 D1: How the doctor shows a Git host failure that is not a refused credential

**Chosen:** catch `SEGitHostUnauthorizedError` (FAIL), then the base `SEGitHostError` (INFO) · **Where:** [`doctor.py:206-228`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L206-L228) · **Source:** FIX-K16+K15 and the review of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Base catch, INFO line | The doctor's exit code is unchanged when the host cannot be read. One catch covers every sibling error. REQ-T08-05 criterion 4 asks for "not read". | Less visible than a WARN. The order of the branches matters. |
| WARN status | More visible. | Named by the worker as an alternative; the reason it lost is not recorded beyond the exit code the INFO keeps. |
| Catch each sibling separately | Each cause could get its own wording. | Repeats the same body, and a new sibling error would escape. |

**Trade-off:** a host that cannot be read is easy to miss in the report, in return for a doctor that never claims the credential is wrong when it could not check it.

**Revisit when:** the follow-up on a missing token is taken, since the same INFO or WARN choice would then cover it.

## <a id="d2"></a>📜 D2: How to test the unreachable host

**Chosen:** an `unreachable` scenario of the existing stand-in · **Where:** [`stand_in_host.py`](../../../tests/lifecycle/doctor/git/stand_in_host.py) · **Source:** FIX-K16+K15

| Option | For | Against |
| --- | --- | --- |
| ✅ New scenario in `StandInHost` | Reuses the existing stand-in. | Its outcome type widens to `SEGitHostError`. |
| A separate stand-in class | Keeps the types narrow. | One more file, and the stand-ins share a method name, which AGENT.md wants on a shared base. |

**Trade-off:** a wider type for less code.

**Revisit when:** the stand-in gains scenarios that need different state.

## <a id="d3"></a>📜 D3: How the e2e healthy-project test avoids a token

**Chosen:** `git_host="plain"` · **Where:** [`test_toolchains.py:68`](../../../tests/e2e/generation/test_toolchains.py#L68) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `git_host="plain"` | Needs no secret and no network. Tests the project's own health. | The test no longer covers the doctor's GitHub credential check, which the adapter and doctor tests cover. |
| Fake token and the `GitHubReplay` server as `git.site` | Keeps the GitHub path in the e2e test. | Needs more set-up in a test about toolchains. |
| Fake token only | Smallest change. | Would still reach the real network. |
| Doctor ignores a missing credential | The test would pass unchanged. | Outside K12's files, and it would weaken the doctor. |

**Trade-off:** the coverage of the credential check stays in the unit and contract tests only.

**Revisit when:** a missing token becomes an INFO line (see the follow-ups of [EXPLAIN.md](EXPLAIN.md)).

## <a id="d4"></a>📜 D4: Where the mapping of GitHub bodies lives

**Chosen:** [`GitHubAnswer`](../../../src/hscaffold/adapter/git/github/answer/answer.py#L24) apart from [`GitHubClient`](../../../src/hscaffold/adapter/git/github/client/client.py#L33) and the adapter · **Source:** read from the diff (PLAN.md tasks K10, K11, K12)

| Option | For | Against |
| --- | --- | --- |
| ✅ Client, answer and adapter as three classes | AGENT.md allows one class per file. Each has its own test folder. | More files and calls between them. |
| All in the adapter | One file. | About 1900 lines in one class, against the one-class-per-file and entity-folder rules. |

**Trade-off:** more files for a transport, a mapping and an operation set that each can be tested alone.

**Revisit when:** a second GitHub-like host would share the client. The reasons the planner gave are not recorded beyond the plan's task split: open point.

## 🧐 Assumptions behind the choices

- Any Git host failure other than a refused credential is shown as an INFO `not read: <cause>` line, with the adapter's action as the fix, following REQ-T08-05 criterion 4: supports [D1](#d1).
