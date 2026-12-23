# 🎫 T4.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements `GitHostAdapter` of T4.02, whose constructor takes `(config, caller)` and which answers a missing capability with a `Degradation` ([`src/hscaffold/adapter/git/host.py`](../../../src/hscaffold/adapter/git/host.py)).
- Every hosting call answers "off" with its feature name, once per run, and the contract suite runs offline on a local bare repository (acceptance criteria 1, 3 and 7 of [TICKET.md](TICKET.md)).
- No process is started by hand: the `process-runnable` and `runnable-factory` conventions allow only an `AsyncRunnable` built by its factory ([`AGENT.md`](../../../AGENT.md)).
- A command, an adapter and its tests follow the file-shape rules, with at most five Python files per folder ([`AGENT.md`](../../../AGENT.md)).
- An adapter never imports another adapter, and a plain remote has no branch protection behind the long-lived-branch guard of the base class.
- The plan was approved with its assumptions ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How Git is run | `GitCommandFactory` driven by `asyncio.run` on a one-worker thread | `subprocess.run` in the adapter | A thread per call, for convention-clean code |
| [📜 D2](#d2) | Where the Git calls live | `PlainRepository` beside the adapter | Everything in the adapter | One more class and folder |
| [📜 D3](#d3) | What an off answer is and how it is reported | `off()` with `INFO` once per feature per instance, never `degrade()` | `degrade()` for every call | The report is per instance, not per run of the engine |
| [📜 D4](#d4) | A push with no remote | A `Degradation` with `off` false, nothing raised | Raising an error | A caller must read the answer |
| [📜 D5](#d5) | Branch names reaching Git | `check-ref-format` then the full `refs/heads/` reference | Trusting the base class guard alone | One extra Git call per push or delete |
| [📜 D6](#d6) | The done check | Local branch before the remote one, `merge-base --is-ancestor` | Remote first, or a squash-aware check | A squash merge, or a merge only on the remote, reads "not merged" |
| [📜 D7](#d7) | Which remote | `origin`, else the first by name | Ask the person, or fail on several | A guess where the specifications are silent |
| [📜 D8](#d8) | Offline proof | Block non-loopback Python sockets | Block every socket | Git's own process is not watched |

## <a id="d1"></a>📜 D1: How Git is run

**Chosen:** `GitCommandFactory` driven by `asyncio.run` on a one-worker thread · **Where:** [`src/hscaffold/adapter/git/plain/repository/repository.py:60-98`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L60-L98) · **Source:** [PLAN.md](PLAN.md), brief of K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Factory command, run on a thread | Respects the `process-runnable` and `runnable-factory` rules; works inside or outside a running event loop; reuses the engine's timeout and error | A thread pool per call |
| `subprocess.run` | Simpler | Starts a process outside an `AsyncRunnable`, which the convention tests refuse |

**Trade-off:** a thread per call, in exchange for staying inside the conventions without a scanner exemption.

**Revisit when:** the adapter methods become async, so no thread is needed.

## <a id="d2"></a>📜 D2: Where the Git calls live

**Chosen:** a `PlainRepository` class · **Where:** [`src/hscaffold/adapter/git/plain/repository/repository.py:22`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L22) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate class | One class per entity; the adapter has no process code; unit tests on real repositories without the adapter | One more folder |
| All in the adapter | One file | A very long file with 20 off answers and the Git calls; harder to test apart |

**Trade-off:** one more class, for a small adapter file of answers.

**Revisit when:** another adapter needs the same Git calls.

## <a id="d3"></a>📜 D3: What an off answer is and how it is reported

**Chosen:** `off()` returns `Degradation(off=True)`, logs `INFO` once per feature on one instance, `DEBUG` after · **Where:** [`src/hscaffold/adapter/git/plain/plain.py:238-263`](../../../src/hscaffold/adapter/git/plain/plain.py#L238-L263) · **Source:** [PLAN.md](PLAN.md) assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ `off()` | The T4.02 contract wants a `Degradation` for each missing capability; no warning noise for a feature the person chose to leave off | Its own method to keep in line with `degrade()` |
| `degrade()` for each call | Already in the base class | It logs a warning every time, wrong for a feature that is off |
| An empty list for `pipeline_files` | Natural for "no files" | The contract requires a `Degradation` (assumption accepted) |

**Trade-off:** "once per run" is once per adapter instance, and `HostResolver` builds one per run; the engine-wide report belongs to later commands.

**Revisit when:** `board publish` or `doctor` need a report across adapters.

## <a id="d4"></a>📜 D4: A push with no remote

**Chosen:** a `Degradation` with `off` false, via `degrade()` · **Where:** [`src/hscaffold/adapter/git/plain/plain.py:133-166`](../../../src/hscaffold/adapter/git/plain/plain.py#L133-L166) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Degradation | Criterion 4 asks that nothing is pushed and the message says so; a missing remote is not a hosting feature | A caller must read the answer |
| Raise an error | Hard to miss | Criterion 4 says the push degrades; the exit code belongs to a later command |

**Trade-off:** the refusal is a warning in the log and a returned value, not an exception.

**Revisit when:** the later command that publishes decides its exit code.

## <a id="d5"></a>📜 D5: Branch names reaching Git

**Chosen:** `git check-ref-format` on `refs/heads/<branch>`, then the full reference on both sides of the push · **Where:** [`src/hscaffold/adapter/git/plain/repository/repository.py:113-128`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L113-L128) · **Source:** review round 1 (blocking fix)

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate and push `refs/heads/x:refs/heads/x` | A plain remote has no protection, so `refs/heads/main` or `x:develop` could change a long-lived branch; the two tests compare the bare repository before and after | An extra Git call |
| Rely on the base class `check_branch` | No extra code | It compares names only, so another spelling passes |

**Trade-off:** one extra invocation per push or delete, for a guard the remote cannot give.

**Revisit when:** the already merged push class for GitHub gets the same fix (recorded in [PROGRESS.md](PROGRESS.md)).

## <a id="d6"></a>📜 D6: The done check

**Chosen:** resolve each name locally, else as `<remote>/<name>`; test with `merge-base --is-ancestor` · **Where:** [`src/hscaffold/adapter/git/plain/plain.py:279-321`](../../../src/hscaffold/adapter/git/plain/plain.py#L279-L321) · **Source:** [PLAN.md](PLAN.md); the review keeps the order as the plan pins it

| Option | For | Against |
| --- | --- | --- |
| ✅ Local first, ancestry | Works from Git alone, no network | A squash merge, or a merge held only by the remote's development branch, reads "not merged" |
| Remote first | Sees merges made elsewhere | Needs a fetch and a reachable remote |
| Detect squash merges | More complete | Needs patch comparison; nobody asked for it |

**Trade-off:** the safe answer is "not merged".

**Revisit when:** the person decides the order (open point in the review).

## <a id="d7"></a>📜 D7: Which remote

**Chosen:** `origin`, else the first remote by name · **Where:** [`src/hscaffold/adapter/git/plain/repository/repository.py:154-176`](../../../src/hscaffold/adapter/git/plain/repository/repository.py#L154-L176) · **Source:** [PLAN.md](PLAN.md) assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ `origin`, else the first | Predictable, no prompt | The specifications name no remote, so it is a guess |
| Fail on several remotes | Never wrong | Blocks people with a normal two-remote setup |

**Trade-off:** a conservative default, recorded as an assumption.

**Revisit when:** the specifications name a remote setting.

## <a id="d8"></a>📜 D8: Offline proof

**Chosen:** the `offline` fixture refuses connections to non-loopback addresses · **Where:** [`tests/contract/git/host/plain/conftest.py:103-129`](../../../tests/contract/git/host/plain/conftest.py#L103-L129) · **Source:** [PLAN.md](PLAN.md), then the review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse non-loopback | Python's own loopback socket pair on Windows still works | Does not watch the `git` process, whose remotes are local folders here |
| Refuse every socket | Strictest | It broke the contract suite on Windows (review blocker, fixed) |

**Trade-off:** the proof covers Python, not Git's child process.

**Revisit when:** a remote is not a local path in the tests.

## 🧐 Assumptions behind the choices

- Once per run means once per adapter instance: supports [D3](#d3).
- `pipeline_files` answers off rather than an empty list: supports [D3](#d3).
- A missing remote is a degradation, not a feature that is off: supports [D4](#d4).
- A squash merge is not detected: supports [D6](#d6).
- `origin` first, else the first by name: supports [D7](#d7).
- The wizard test runs on a real registry with no Git host entries, approved by the person, with no mock: supports [D2](#d2) only in that every host now has an adapter.
- The Degradation value and the Off answer follow I-T03-01, to be confirmed by the owner: supports [D3](#d3).
