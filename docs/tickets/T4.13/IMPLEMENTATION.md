# 🎫 T4.13: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the interface of T4.08, and the contract suite must pass on a recorded API ([`TICKET.md`](TICKET.md), criteria 1 to 8).
- A list the board lacks is reported and never created (criterion 5, BR-F6-06).
- No credential value appears in an answer, a log or an error (criterion 7, REQ-T08-03).
- An adapter imports the engine's interfaces and never another adapter ([`AGENT.md`](../../../AGENT.md), layout rule).
- No Trello account was available, so the API could only be recorded from its public reference.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a card is recognised | Roadmap ID at the start of the name | A custom field or the description | Any capitals-and-digits word is taken as an ID |
| [📜 D2](#d2) | Where Trello's missing links and milestones go | Description block plus attachment, milestone as a label, degradations | Refuse the operation | Links are text, not native |
| [📜 D3](#d3) | A missing list on a move | Name it and raise, never create | Create the list | The person must create the list |
| [📜 D4](#d4) | How credentials travel | `Authorization` header, text in the body, secrets checked | Key and token in the query string | A non-ASCII credential is refused |
| [📜 D5](#d5) | Closing a card | Trello's complete mark | Archive the card | The card stays in its list |
| [📜 D6](#d6) | Verifying without an account | Stand-in server from the public reference | A live board | Behaviour not tried on live Trello |

## <a id="d1"></a>📜 D1: How a card is recognised

**Chosen:** the ID at the start of the name, ended by a space, a colon or the end · **Where:** [`src/hscaffold/adapter/pm/trello/trello.py:69`](../../../src/hscaffold/adapter/pm/trello/trello.py#L69) · **Source:** read from the diff, and review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ ID in the name | A title such as `T4.13: Trello adapter` is found again, so creating twice makes one card (criterion 2) | The pattern takes `Q3 planning` as an ID |
| Jira's shapes (`P<n>`, `E<n>.<n>`, `T<n>.<n>`) | Stricter, already used by the Jira adapter | Not adopted here: left as a follow-up |

**Trade-off:** a person's own card may be listed as a ticket.

**Revisit when:** the follow-up on the ID shapes is done.

## <a id="d2"></a>📜 D2: Links and milestones that Trello lacks

**Chosen:** write the link in the description block and attach the target, report a degradation; a milestone is a label · **Where:** [`src/hscaffold/adapter/pm/trello/trello.py:556`](../../../src/hscaffold/adapter/pm/trello/trello.py#L556) · **Source:** the ticket's criterion 3 and REQ-T04-09

| Option | For | Against |
| --- | --- | --- |
| ✅ Description and attachment, with a degradation | Matches criterion 3, and the link can be read back | The link is text, not a Trello link type |
| Refuse the operation | Honest about Trello's limits | Breaks the contract suite, which expects a degradation |

**Trade-off:** parent and blocked-by are readable but not enforced by Trello.

**Revisit when:** REQ-T04-09's Proposed points are confirmed against the live API.

## <a id="d3"></a>📜 D3: A missing list on a move

**Chosen:** name the list and raise a column error · **Where:** [`src/hscaffold/adapter/pm/trello/trello.py:290`](../../../src/hscaffold/adapter/pm/trello/trello.py#L290) · **Source:** criterion 5

| Option | For | Against |
| --- | --- | --- |
| ✅ Report, never create | Required by criterion 5 | The person creates the list |
| Create the list | The move succeeds | Forbidden: "does not create it unasked" |

**Trade-off:** one extra manual step.

**Revisit when:** the `doctor` wiring of P6 asks the person before creating.

## <a id="d4"></a>📜 D4: How credentials travel

**Chosen:** an `Authorization` header, card text in the form body, and a refusal of unusable characters before any call · **Where:** [`src/hscaffold/adapter/pm/trello/api/api.py:155`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L155) and [`:380`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L380) · **Source:** review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Header and body | A ten-thousand-character description is no longer part of the address; the key stays out of URLs and logs | The token is still in the path of `GET /tokens/<token>`, which is never logged |
| Key and token in the query | Simplest call | Secrets and long text in the address |

**Trade-off:** a credential with a non-ASCII character is refused like one with a line break.

**Revisit when:** Trello lets the token be read without the path.

## <a id="d5"></a>📜 D5: Closing a card

**Chosen:** set the complete mark and keep the card with its members · **Where:** [`src/hscaffold/adapter/pm/trello/trello.py:631`](../../../src/hscaffold/adapter/pm/trello/trello.py#L631) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Complete mark | The card stays in its list, readable back | A closed card is not archived |
| Archive the card | Clears the board | Not recorded as considered by a worker (open point) |

**Trade-off:** a Proposed point of REQ-T04-09.

**Revisit when:** the specification confirms the closing.

## <a id="d6"></a>📜 D6: Verifying without an account

**Chosen:** a stand-in server and a recording written from Trello's public reference · **Where:** [`tests/contract/pm/trello/server/handler.py`](../../../tests/contract/pm/trello/server/handler.py) · **Source:** the plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Stand-in | Runs on Windows, macOS and Linux with no account | Not tried on live Trello |
| A live board | Real behaviour | No account was available |

**Trade-off:** create, update and move one card on a real board before relying on the adapter.

**Revisit when:** an account is available.

## 🧐 Assumptions behind the choices

- A phase is a card, a milestone is a label, and closing sets the complete mark: supports [D2](#d2) and [D5](#d5).
- A 401 names both credentials: supports [D4](#d4).
- The token needs read and write only: supports [D4](#d4).
- The stand-in follows Trello's public reference: supports [D6](#d6).
- A non-ASCII credential is refused: supports [D4](#d4).
