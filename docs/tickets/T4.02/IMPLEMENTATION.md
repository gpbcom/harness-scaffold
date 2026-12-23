# 🎫 T4.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The interface covers branches, pull requests, labels, automerge, CI status, branch protection and issue forms, and an adapter lacking a call fails the contract suite by name ([TICKET.md](TICKET.md), [REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).
- An agent never takes an action reserved to a person ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- An adapter is found through the registry, its name being the value of `git.host` ([I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
- The operations and their data come from [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md); models are Pydantic, one class and one folder per entity, and never log ([`AGENT.md`](../../../AGENT.md)).
- The type check and the convention tests pass on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the reserved guard lives | Concrete public method in the base, abstract hook per adapter | Each adapter guards its own reserved methods | Two methods per reserved operation |
| [📜 D2](#d2) | Which calls refuse a long-lived branch | `push_branch` and `delete_branch`, every caller | `delete_branch` only, as the page marks it | Stricter than the page for push |
| [📜 D3](#d3) | How an unsupported operation answers | A returned `Degradation`, logged as a WARNING | Raise an error | Every return type is a union |
| [📜 D4](#d4) | The caller's role | A `GitCaller` given to the constructor, default agent | A parameter on each call | A person's command must say so |
| [📜 D5](#d5) | Where the suite lives | `tests/contracts/git_hosts/` | `tests/contracts/git/` of the page | Differs from the page |
| [📜 D6](#d6) | Unrequired operations | Signatures only | Leave them out | Untested until T4.03 to T4.07 |

## <a id="d1"></a>📜 D1: Where the reserved guard lives

**Chosen:** the public reserved methods are concrete and call `check_caller`, then an abstract `_hook` · **Where:** [`src/hscaffold/adapters/git/git_host.py:245-262`](../../../src/hscaffold/adapters/git/git_host.py#L245-L262) and [`:331-345`](../../../src/hscaffold/adapters/git/git_host.py#L331-L345) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Guard in the base, hook in the adapter | No adapter can skip the guard; one place to read; the contract's `check_reserved` still catches an adapter that overrides the public method ([`git_host_contract.py:131`](../../../tests/contracts/git_hosts/git_host_contract.py#L131)) | Two methods per reserved operation |
| Each adapter guards itself | One method per operation | Four adapters (T4.03 to T4.07) each repeat a safety rule of REQ-T08-04 |

**Trade-off:** more methods for a guard that cannot be forgotten.

**Revisit when:** an operation needs a different guard per host.

## <a id="d2"></a>📜 D2: Which calls refuse a long-lived branch

**Chosen:** `push_branch` and `delete_branch` refuse the configured main and development branches for every caller · **Where:** [`git_host.py:91`](../../../src/hscaffold/adapters/git/git_host.py#L91), [`git_host.py:264-282`](../../../src/hscaffold/adapters/git/git_host.py#L264-L282) · **Source:** PLAN.md assumptions, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Push and delete, every caller | Extends REQ-T08-04 and BR-F6-01 (long-lived branches change only through pull requests); the conservative reading (TKT-8) | Stricter than the page for push |
| Delete only | What I-T03-01 marks | A push to `main` stays open |

**Trade-off:** a person cannot push to a long-lived branch through the adapter. The match is exact on the stripped name, so `refs/heads/main` passes (follow-up 1 of [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** T4.03 first calls `push_branch`, at the latest.

## <a id="d3"></a>📜 D3: How an unsupported operation answers

**Chosen:** `degrade()` logs a WARNING and returns a `Degradation`; operations that only act return `Optional[Degradation]` · **Where:** [`git_host.py:284-297`](../../../src/hscaffold/adapters/git/git_host.py#L284-L297) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Return a `Degradation` | I-T03-01 asks for a reported degradation; nothing is dropped in silence; plain Git's Off is `off=True` | Every caller handles a union |
| Raise an error | One path for a failure | A missing feature is no failure; the page names a degradation |

**Trade-off:** union return types in exchange for no silent loss.

**Revisit when:** callers of P5 find the unions hard to handle.

## <a id="d4"></a>📜 D4: The caller's role

**Chosen:** a `GitCaller` handed to the constructor, default `agent` · **Where:** [`git_host.py:114-134`](../../../src/hscaffold/adapters/git/git_host.py#L114-L134), [`host_resolver.py:64`](../../../src/hscaffold/adapters/git/host_resolver.py#L64) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Constructor argument, default agent | The most conservative default; one value per adapter | A person's command must build it as person |
| A parameter on each call | The role is visible at every call | Signatures of 27 operations change, and a forgotten value is unguarded |

**Trade-off:** who sets `person` is left to P5.

**Revisit when:** P5 adds the agents and the person's commands.

## <a id="d5"></a>📜 D5: Where the suite lives

**Chosen:** `tests/contracts/git_hosts/` · **Where:** [`tests/contracts/git_hosts/git_host_contract.py`](../../../tests/contracts/git_hosts/git_host_contract.py) · **Source:** PLAN.md, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ `git_hosts/` | The roadmap row, the ticket's source, says so | The interface page says `tests/contracts/git/` |
| `git/` | The interface page | Disagrees with the roadmap row |

**Trade-off:** the two pages differ. The README of the contracts records the path ([`tests/contracts/README.md`](../../../tests/contracts/README.md)).

**Revisit when:** the interface page is corrected.

## <a id="d6"></a>📜 D6: Operations the roadmap row does not list

**Chosen:** accounts, milestones, workflows, releases and pipeline files are signatures only · **Where:** [`git_host.py:400-639`](../../../src/hscaffold/adapters/git/git_host.py#L400-L639) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Signatures, all 27 pinned | The page lists them, so adapters cannot drift | Contract checks missing for some (follow-up 4) |
| Only the operations of the row | Less to build | The interface would be incomplete against the page |

**Trade-off:** milestones, `close_milestone`, `list_branches` and `create_release` are never asserted to degrade.

**Revisit when:** T4.01 and T4.03 land.

## 🧐 Assumptions behind the choices

- The reserved set is the interface page's, plus the long-lived guard for push: supports [D1](#d1) and [D2](#d2).
- The contract suite lives in `tests/contracts/git_hosts/` (roadmap row): supports [D5](#d5).
- Operations the roadmap row does not list are signatures only: supports [D6](#d6).
- `Degradation` and the `SEGitHost*Error` names are built as the page names them: supports [D3](#d3).
