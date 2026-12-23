# 🎫 T5.13: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A second run on the same record changes nothing, and a changed answer is rewritten (acceptance criteria 4, [TICKET.md](TICKET.md)).
- Nothing is invented: the reviewer refuses any statement the record does not hold (criterion 3, [BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
- An unconfirmed record generates nothing, and no agent commits (criteria 2 and 5, [BR-F11-06](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).
- At most five Python files per folder, and no logic in a command class ([AGENT.md](../../../AGENT.md)).
- A refused page must be recoverable by the person ([UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a second run knows what is done | A ledger file with a digest per item | Compare the pages with the record each time | A file the specifications do not name |
| [📜 D2](#d2) | Where the command lives | A new sub-folder `command/spec/generation/` | `command/spec/generate.py` as the ticket names it | The path differs from the ticket |
| [📜 D3](#d3) | How a deleted refused further page is recovered | Drop its entry before the topic loop, and guard `_remember` | Guard `_remember` only, or drop inside `_topic` | Two places handle one case |
| [📜 D4](#d4) | How the recovery is tested | The test deletes the page and its links, then runs again | Delete only the page | A longer test |
| [📜 D5](#d5) | Tries per topic | Three, one topic at a time | No stated number | An invented bound |

## <a id="d1"></a>📜 D1: How a second run knows what is done

**Chosen:** a ledger in `<specs>/.generation.json` · **Where:** [`src/hscaffold/module/spec/generation/ledger/ledger.py:56`](../../../src/hscaffold/module/spec/generation/ledger/ledger.py#L56) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Ledger with the SHA-256 of each item ([`item.py:39`](../../../src/hscaffold/module/spec/generation/item/item.py#L39)) | A changed answer is told apart from an unchanged one, and the file is written atomically and not at all when unchanged ([`ledger.py:84`](../../../src/hscaffold/module/spec/generation/ledger/ledger.py#L84)) | The specifications do not name the file |
| Compare pages with the record | No new file | Agent prose cannot be compared with an answer, so criterion 4 would not be met reliably (my reading, not a measurement) |

**Trade-off:** one hidden file beside the pages, the most conservative way to meet criterion 4.

**Revisit when:** the specifications name where generation state is kept.

## <a id="d2"></a>📜 D2: Where the command lives

**Chosen:** [`src/hscaffold/command/spec/generation/generate.py`](../../../src/hscaffold/command/spec/generation/generate.py) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ New sub-folder | Keeps `command/spec/` within five files | The path differs from the one TICKET.md names |
| `command/spec/generate.py` | The path of the ticket | It would be a sixth Python file, past the limit |

**Trade-off:** a one-file folder.

**Revisit when:** `command/spec/` is regrouped by entity.

## <a id="d3"></a>📜 D3: How a deleted refused further page is recovered

**Chosen:** drop its entry at the start of `_generate` and guard `_remember` · **Where:** [`src/hscaffold/module/spec/generation/generation.py:411-416`](../../../src/hscaffold/module/spec/generation/generation.py#L411-L416) and [`:263-267`](../../../src/hscaffold/module/spec/generation/generation.py#L263-L267) · **Source:** FIX-K09+K04+K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop before the topic loop, plus the guard | The ledger stays clean even when the run exits early, and the guard covers a file that vanishes during a run | Two places handle one case |
| Guard `_remember` only | One place | The stale entry stays until a topic runs (a worker's alternative) |
| Drop inside `_topic` | Next to the topic | Named by the worker, with no reason against recorded: open point |

**Trade-off:** the guard has no test of its own (a follow-up).

**Revisit when:** a second way to lose a further page appears.

## <a id="d4"></a>📜 D4: How the recovery is tested

**Chosen:** delete the page and strip its links, then run with `ledger_only` · **Where:** [`tests/module/spec/generation/test_generation.py:207-231`](../../../tests/module/spec/generation/test_generation.py#L207-L231) · **Source:** FIX-K09+K04+K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Delete the page and its links | Matches what a person does | Longer |
| Delete only the page | Short | Fails on the dangling-link finding |

**Trade-off:** test length for fidelity to the real recovery path.

**Revisit when:** a command removes a page with its links.

## <a id="d5"></a>📜 D5: Tries per topic

**Chosen:** `TRIES_MAX = 3`, topics one at a time · **Where:** [`src/hscaffold/module/spec/generation/generation.py:64`](../../../src/hscaffold/module/spec/generation/generation.py#L64) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Three tries, one topic at a time | Next free IDs never collide | Slower than parallel writers |
| Other bound or parallel topics | Not named by anyone | Open point: no reason was given |

**Trade-off:** the specifications give no number, so three is an assumption.

**Revisit when:** the specifications fix a number of tries.

## 🧐 Assumptions behind the choices

- The ledger file name and three tries are assumptions of PLAN.md: support [D1](#d1) and [D5](#d5).
