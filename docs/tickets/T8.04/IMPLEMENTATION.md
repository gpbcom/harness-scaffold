# 🎫 T8.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The container is ephemeral and non-root, sees the specifications only as a read-only checked export and never the code, and has no way out but the allowlist ([BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).
- A failed run is marked aborted with its reason ([UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)), and one event delivered twice gives one run ([reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- A class that runs subclasses `AsyncRunnable` and is built by its factory, one class per file, at most five Python files per folder, and a command class holds no logic ([`AGENT.md`](../../../AGENT.md)).
- Tests prefer real processes to mocks ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the egress proxy runs | On the host, bound to the gateway of a per-run internal network | A sidecar container | Relies on the host reaching the bridge gateway |
| [📜 D2](#d2) | Who manages the network | A new `RunnerNetwork` runnable with its factory | Runtime commands inside `IsolatedRun` or `RunnerContainer` | Two more files and a constructor argument |
| [📜 D3](#d3) | Which network the container uses | A per-run name passed to `RunnerContainer` | The fixed `settings.network` | Container needs one more argument |
| [📜 D4](#d4) | How failures are recorded | `close` aborts a record still running, `run` records a non-zero exit | A broad `except`, or a new status | One generic reason for an interruption |
| [📜 D5](#d5) | What the doctor probes through | An internal network when a runtime exists, loopback otherwise | Always loopback, or fail without a runtime | Fixed doctor network name can clash |
| [📜 D6](#d6) | How the container runtime is faked in tests | A real stand-in process that logs its calls | `unittest.mock` | A script to maintain |
| [📜 D7](#d7) | Where the new run tests live | Sub-folders `run/network/` and `run/failure/` | Files in `run/` | Deeper test tree |

## <a id="d1"></a>📜 D1: Where the egress proxy runs

**Chosen:** the proxy stays on the host and binds to the gateway of the run's internal network (`network create --internal`) · **Where:** [`src/hscaffold/module/qa/runner/run/run.py:246-251`](../../../src/hscaffold/module/qa/runner/run/run.py#L246-L251) · **Source:** FIX task of the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Host proxy on the gateway | No extra image to build or ship. Not exposed to the LAN. A client that ignores `HTTP_PROXY` reaches nothing | Relies on the host firewall letting the bridge reach its gateway. Not supported on Docker Desktop or rootless Podman, where the run fails closed |
| Sidecar container on the internal network and outside | Would not depend on the gateway being a host address | An extra image, and nothing builds even the runner image yet (follow-up) |
| Bind to `0.0.0.0` | Works on every setup | Exposes the proxy to the LAN |

**Trade-off:** portability is given up for a smaller and safer design; an unsupported setup aborts as `aborted-env` instead of leaking.

**Revisit when:** Docker Desktop or rootless Podman must be supported.

## <a id="d2"></a>📜 D2: Who manages the network

**Chosen:** `RunnerNetwork`, an `AsyncRunnable` with its factory, creates the network, reads the gateway and removes it in `close` · **Where:** [`src/hscaffold/module/qa/runner/container/network/network.py:126`](../../../src/hscaffold/module/qa/runner/container/network/network.py#L126) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ A runnable of its own | One class per file, and the runnable and process rules hold. `close` is safe at any point ([`network.py:154`](../../../src/hscaffold/module/qa/runner/container/network/network.py#L154)). The doctor reuses it | Two more files and a new constructor argument for the container |
| Runtime commands inside `IsolatedRun` | Fewer files | Mixes the run's ledger logic with runtime calls, and the doctor could not reuse it |
| Create the network inside `RunnerContainer` | One place for container things | The proxy needs the gateway before the container exists |

**Trade-off:** more files for clear ownership.

**Revisit when:** a second thing needs per-run runtime resources, which would suggest a shared resource base.

## <a id="d3"></a>📜 D3: Which network the container uses

**Chosen:** `RunnerContainer` takes the network name as an argument and `command_line` no longer reads `settings.network` · **Where:** [`src/hscaffold/module/qa/runner/container/container.py:107`](../../../src/hscaffold/module/qa/runner/container/container.py#L107) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Per-run name | No collision between concurrent runs. A test pins that the container uses the network the run created | The name embeds the run ID, whose release part is `\S+` (sanitising is a follow-up) |
| Fixed `settings.network` | No new argument | Two concurrent runs share or clash on one network |

**Trade-off:** the name must be valid for the runtime.

**Revisit when:** the release pattern is restricted (see the follow-ups).

## <a id="d4"></a>📜 D4: How failures are recorded

**Chosen:** `close` marks a record still `running` as `aborted-env`, and `run` records a non-zero exit explicitly · **Where:** [`src/hscaffold/module/qa/runner/run/run.py:183`](../../../src/hscaffold/module/qa/runner/run/run.py#L183) and [`run.py:286`](../../../src/hscaffold/module/qa/runner/run/run.py#L286) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ `close` and an explicit exit check | `close` always runs, so every failure path and an interruption are covered. No broad `except` ([`AGENT.md`](../../../AGENT.md)) | The reason for a run closed early is generic |
| A broad `except` around `initialize` and `run` | A precise reason per failure | Against the "catch specific types" rule |
| A new status `aborted-failure` | A name apart from environment problems | The enum already holds `aborted-env`; a new status is outside the specifications |

**Trade-off:** the `aborted-env` mapping is an assumption (below). `close` skips a duplicate record, so it never overwrites another process's live run.

**Revisit when:** the specifications name a status for a failed container.

## <a id="d5"></a>📜 D5: What the doctor probes through

**Chosen:** with a runtime it creates an internal network and probes through its gateway, otherwise it probes on loopback and warns · **Where:** [`src/hscaffold/module/qa/runner/doctor/doctor.py:267`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L267) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Network when a runtime exists | The probe matches the container's path. Machines without a runtime keep the warning-only behaviour | Fixed name `<prefix>-doctor` clashes between two doctors or after a killed one (follow-up) |
| Always loopback | Simple, no runtime needed | Proves nothing about the path the container takes |
| Fail without a runtime | Strict | Breaks machines that only check the allowlist |

**Trade-off:** a possible clash on the doctor's network name.

**Revisit when:** doctors run in parallel, for example in CI.

## <a id="d6"></a>📜 D6: How the container runtime is faked in tests

**Chosen:** a stand-in runtime process logs each call to `HSCAFFOLD_STAND_IN_LOG` and answers `network create`, `inspect` and `rm`, with switches for the gateway and a failing create · **Where:** [`tests/e2e/qa/runner/stand_in_runtime.py`](../../../tests/e2e/qa/runner/stand_in_runtime.py) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Real stand-in process | Keeps tests on real processes ([`AGENT.md`](../../../AGENT.md)). Asserts the order of create, run and rm | A script to keep in step with the real runtime's output |
| `unittest.mock` | Less code | Forbidden by [`AGENT.md`](../../../AGENT.md) |

**Trade-off:** no test reaches a real runtime (follow-up).

**Revisit when:** a real-runtime test, skipped when none is present, is added.

## <a id="d7"></a>📜 D7: Where the new run tests live

**Chosen:** [`tests/e2e/qa/runner/run/network/`](../../../tests/e2e/qa/runner/run/network/) and [`run/failure/`](../../../tests/e2e/qa/runner/run/failure/) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folders | `run/` already held five Python files, the limit | Deeper tree |
| Files in `run/` | Flat | A sixth file breaks the five-file rule |

**Trade-off:** none beyond depth. **Revisit when:** the rule changes.

## 🧐 Assumptions behind the choices

- A failure after the claim is stored as `aborted-env` with a `failure` sentence: supports [D4](#d4).
- The proxy runs on the host, on the network gateway, and a run fails closed where the gateway cannot be bound: supports [D1](#d1).
