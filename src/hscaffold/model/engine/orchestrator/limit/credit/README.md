<p align="center">
  <h1 align="center">🪙 <code>model/credit/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the credit check</b>: the <b>budget</b> of each provider, the <b>policy</b> that holds them, the
  <b>shares</b> and <b>grants</b> that agents take from them, the <b>holds</b> after a rate-limit answer and the
  <b>waits</b> shown in the progress report, each a <b>Pydantic model</b> that <b>refuses</b> a bad field and says
  <b>which field</b> is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** T5.14 writes the models `CreditBudget`, `CreditPolicy`, `CreditShare`, `CreditGrant`, `CreditHold` and
> `CreditWait` with its enum `CreditWaitReason`, and their exceptions. The credit check that reads and writes the shared
> ledger is in [`engine/orchestrator/limit/credit/`](../../../../../engine/orchestrator/README.md), which uses these models.
> The keys of `orchestrator.credit` stay **Proposed** in
> [REQ-T06-09](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A provider of language models limits how many requests and how many tokens a machine may send per minute. Every
agent of every ticket session on the machine spends from the same budget, so the credit check must know, for each
provider, what the budget is, which share each agent holds, and when a provider has answered with a rate limit. This
folder holds the data those checks read and write, one entity per folder, as the one-folder-per-entity rule of `AGENT.md` asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`budget/`](budget/) | `CreditBudget` | The requests and the tokens per minute of one provider, under `orchestrator.credit` |
| [`policy/`](policy/) | `CreditPolicy` | The budget of each provider, and the back-off after a rate-limit answer |
| [`share/`](share/) | `CreditShare` | The part of a provider's budget that one agent holds while it runs |
| [`grant/`](grant/) | `CreditGrant` | The credit an agent was given to start, written in the ledger every session shares |
| [`hold/`](hold/) | `CreditHold` | The hold on a provider after a rate-limit answer, shared by every session |
| [`wait/`](wait/) | `CreditWait`, `CreditWaitReason` | An agent that is ready and waits for credit, with the reason, as the progress report shows it |

The enum is in [`wait/enums.py`](wait/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| One credit check, shared by every session of the machine, that holds new agents after a rate-limit answer | [REQ-T06-09](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [D41](../../../../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md) |
| The line of a waiting agent in the progress report | [S-F5-01](../../../../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) |
| Ticket runs that never saturate the machine | [BR-F5-09](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| Running a ticket in waves, with each agent holding its credit | [UC-F5-04](../../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |

## 💼 Business logic

- **One budget per provider, shared by every session.** `CreditBudget` gives the requests per minute and the tokens per
  minute that all the sessions of a machine may spend together on one provider. Either may be left out, which means
  no limit on it. Both must be whole numbers of at least 1, so that a budget can never be zero by mistake.
- **A share for each agent.** `CreditShare` is the slice of that budget one agent holds while it runs. A share may be
  zero, because an agent may hold nothing on one axis.
- **A grant is a record.** `CreditGrant` says which provider, which task, which share and when, so that the ledger
  shows who spent what. Its time is always stored in UTC.
- **A rate limit holds the provider, not one agent.** When a provider answers with a rate limit, `CreditHold` stops new
  agents of that provider until `until`. The back-off doubles from 30 seconds up to 600 seconds (`CreditPolicy`), so the
  longer a provider keeps refusing, the longer the hold lasts.
- **A wait says why.** `CreditWait` names the reason an agent waits: `rate-limited`, `requests-spent` or
  `tokens-spent`. A rate-limited wait must say when the hold ends, and the progress report shows that time in UTC.

Rules: [D41](../../../../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md) (one credit
check shared by every session), [BR-F5-09](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
(the machine is never saturated), [D37](../../../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
(Pydantic models, no `@classmethod`, and the layers of `model/`) and [D38](../../../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md)
(kebab-case data names, such as `rate-limited` and the provider ids).

## ⚙️ How it works

```mermaid
classDiagram
    class CreditPolicy {
        +Dict budgets
        +budget_for(provider) CreditBudget
        +backoff_s(step) float
    }
    class CreditBudget {
        +int requests_per_minute
        +int tokens_per_minute
    }
    class CreditShare {
        +int requests_per_minute
        +int tokens_per_minute
    }
    class CreditGrant {
        +str provider
        +str task
        +datetime taken_at
        +str share_id
    }
    class CreditHold {
        +datetime until
        +datetime reported_at
        +int backoff_step
        +str met_by
        +active(now) bool
    }
    class CreditWait {
        +str task
        +str provider
        +CreditWaitReason reason
        +datetime until
        +summary str
    }
    CreditPolicy "1" o-- "*" CreditBudget : budgets by provider
    CreditGrant "1" *-- "1" CreditShare : share
    CreditWait --> CreditWaitReason : reason
```

The models are plain data with validation. Each one is a frozen Pydantic model that forbids unknown fields, and each
field has a `mode="before"` validator that accepts the raw input, checks it and raises its own `SE` exception, naming the
field, the value it was given and what it must be. The exceptions of each entity share one file in its `exception/`
folder, under a base class of their own.

1. **Budgets.** [`CreditBudget`](budget/budget.py) reads the section `orchestrator.credit` of a provider. Its two
   limits are optional, and `None` means no limit. Booleans are refused where a number is expected.
2. **Policies.** [`CreditPolicy`](policy/policy.py) holds the budgets by provider id, which must be kebab-case. Its
   `backoff_s(step)` returns 30 seconds at step 0, doubles at each step, and never exceeds 600 seconds. `budget_for`
   returns `None` for a provider that has no budget, so the caller knows the provider is not limited.
3. **Shares.** [`CreditShare`](share/share.py) takes the two counts an agent may spend. Its keys are written with dashes
   (`requests-per-minute`) in the files it is read from, through an alias generator.
4. **Grants.** [`CreditGrant`](grant/grant.py) checks the provider, the task and the share, and an optional share id of
   32 lower-case hexadecimal characters. Its `taken_at` must carry an offset, and is converted to UTC.
5. **Holds.** [`CreditHold`](hold/hold.py) keeps `until` and `reported_at` in UTC, and a `backoff_step` that starts at 0.
   Its `met_by` names the task that met the rate limit, so the progress report can say which agent hit it, and is
   `None` when that is not known. `active(now)` is `True` while `now` is before `until`.
6. **Waits.** [`CreditWait`](wait/wait.py) checks its task and provider, and its reason against `CreditWaitReason`. A
   model validator refuses a `rate-limited` wait without an `until`. Its `summary` property returns the line of the
   progress report for the reason: the hold's end in UTC for a rate limit, or the spent counter for the budget.

**Fields at a glance.**

| Model | Field (key) | Type | Default | Rule |
| --- | --- | --- | --- | --- |
| `CreditBudget` | `requests_per_minute` (`requests-per-minute`) | `Optional[int]` | `None`, no limit | A whole number of `REQUESTS_PER_MINUTE_MIN` (1) or more, never a bool |
| `CreditBudget` | `tokens_per_minute` | `Optional[int]` | `None`, no limit | A whole number of `TOKENS_PER_MINUTE_MIN` (1) or more |
| `CreditPolicy` | `budgets` | `Dict[str, CreditBudget]` | `{}` | `None` becomes `{}`. Each key a kebab-case provider id (`PROVIDER_ID`), each value a budget or a mapping one accepts |
| `CreditShare` | `requests_per_minute` | `int` | required | A whole number of 0 or more |
| `CreditShare` | `tokens_per_minute` | `int` | required | A whole number of 0 or more |
| `CreditGrant` | `provider` | `str` | required | Stripped, kebab-case (`PROVIDER_PATTERN`) |
| `CreditGrant` | `task` | `str` | required | Letters, digits, dots, underscores and hyphens, starting with a letter or a digit (`TASK_PATTERN`) |
| `CreditGrant` | `share` | `CreditShare` | required | A share or a mapping it accepts |
| `CreditGrant` | `taken_at` (`taken-at`) | `datetime` | required | Timezone-aware, ISO 8601 text accepted, kept in UTC |
| `CreditGrant` | `share_id` (`share-id`) | `Optional[str]` | `None` | 32 lowercase hexadecimal characters |
| `CreditHold` | `until` | `datetime` | required | Timezone-aware, kept in UTC |
| `CreditHold` | `reported_at` (`reported-at`) | `datetime` | required | Timezone-aware, kept in UTC |
| `CreditHold` | `backoff_step` (`backoff-step`) | `int` | `0` | `BACKOFF_STEP_MIN` (0) or more, `None` becomes `0` |
| `CreditHold` | `met_by` (`met-by`) | `Optional[str]` | `None` | The task that met the rate limit, stripped and non-empty when given |
| `CreditWait` | `task`, `provider` | `str` | required | As in `CreditGrant` |
| `CreditWait` | `reason` | `CreditWaitReason` | required | A reason or its value |
| `CreditWait` | `until` | `Optional[datetime]` | `None` | Timezone-aware, kept in UTC, required when the reason is `rate-limited` |

`CreditPolicy.backoff_s(step)` is `30 * 2 ** step` seconds, with the exponent capped at 32 and the result at
`BACKOFF_S_MAX` (600), and refuses a negative or non-integer step with `SECreditPolicyInvalidBackoffStep`. The summary
of a `CreditWait` reads `waiting for credit: <provider>, rate limited until HH:MM:SS UTC`,
`..., requests per minute spent` or `..., tokens per minute spent`.

### The exceptions

Each model has a base that derives from `SEInvalidModelException` and one subclass per refused field or rule.

[`budget/exception/credit_budget_exceptions.py`](budget/exception/credit_budget_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidCreditBudgetException` | An invalid CreditBudget is provided. |
| `SECreditBudgetInvalidRequestsPerMinute` | An invalid ``requests-per-minute`` is provided. |
| `SECreditBudgetInvalidTokensPerMinute` | An invalid ``tokens-per-minute`` is provided. |

[`grant/exception/credit_grant_exceptions.py`](grant/exception/credit_grant_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidCreditGrantException` | Base class of every exception raised while validating a credit grant. |
| `SECreditGrantInvalidProvider` | An invalid ``provider`` is provided. |
| `SECreditGrantInvalidShare` | An invalid ``share`` is provided. |
| `SECreditGrantInvalidShareId` | An invalid ``share_id`` is provided. |
| `SECreditGrantInvalidTakenAt` | An invalid ``taken_at`` is provided. |
| `SECreditGrantInvalidTask` | An invalid ``task`` is provided. |

[`hold/exception/credit_hold_exceptions.py`](hold/exception/credit_hold_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidCreditHoldException` | Base class of every exception raised while validating a credit hold. |
| `SECreditHoldInvalidBackoffStep` | An invalid ``backoff_step`` is provided. |
| `SECreditHoldInvalidReportedAt` | An invalid ``reported_at`` is provided. |
| `SECreditHoldInvalidUntil` | An invalid ``until`` is provided. |

[`policy/exception/credit_policy_exceptions.py`](policy/exception/credit_policy_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidCreditPolicyException` | An invalid CreditPolicy is provided. |
| `SECreditPolicyInvalidBackoffStep` | An invalid back-off ``step`` is provided. |
| `SECreditPolicyInvalidBudgets` | Invalid ``budgets`` are provided. |

[`share/exception/credit_share_exceptions.py`](share/exception/credit_share_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidCreditShareException` | Base class of every exception raised while validating a credit share. |
| `SECreditShareInvalidRequestsPerMinute` | An invalid ``requests_per_minute`` is provided. |
| `SECreditShareInvalidTokensPerMinute` | An invalid ``tokens_per_minute`` is provided. |

[`wait/exception/credit_wait_exceptions.py`](wait/exception/credit_wait_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidCreditWaitException` | Base class of every exception raised while validating a credit wait. |
| `SECreditWaitInvalidProvider` | An invalid ``provider`` is provided. |
| `SECreditWaitInvalidReason` | An invalid ``reason`` is provided. |
| `SECreditWaitInvalidTask` | An invalid ``task`` is provided. |
| `SECreditWaitInvalidUntil` | An invalid ``until`` is provided. |
| `SECreditWaitRateLimitedWithoutUntil` | A rate-limited wait has no ``until``. |

## 🕸️ Code graph

![graphify graph of model/credit](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Among the nodes it shows are `CreditWait`, `CreditGrant`,
`CreditBudget` and `CreditHold`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/engine/orchestrator/limit/credit
```

## 📁 Structure

```text
credit/
├── __init__.py     # The credit models package
├── budget/         # CreditBudget, one provider's limits under orchestrator.credit
│   ├── budget.py   # The requests and tokens per minute, with their validators
│   └── exception/  # SEInvalidCreditBudgetException and its field errors
├── grant/          # CreditGrant, the credit given to an agent to start
│   ├── grant.py    # Provider, task, share, taken_at and share id
│   └── exception/  # SEInvalidCreditGrantException and its field errors
├── hold/           # CreditHold, the hold on a provider after a rate limit
│   ├── hold.py     # until, reported_at, backoff_step and active
│   └── exception/  # SEInvalidCreditHoldException and its field errors
├── policy/         # CreditPolicy, the budgets by provider and the back-off
│   ├── policy.py   # Budgets by provider id, budget_for and backoff_s
│   └── exception/  # SEInvalidCreditPolicyException and its field errors
├── share/          # CreditShare, the part of a budget one agent holds
│   ├── share.py    # Requests and tokens per minute, with their validators
│   └── exception/  # SEInvalidCreditShareException and its field errors
└── wait/           # CreditWait, an agent waiting for credit
    ├── enums.py    # CreditWaitReason: rate-limited, requests-spent, tokens-spent
    ├── wait.py     # Task, provider, reason, until and the progress report summary
    └── exception/  # SEInvalidCreditWaitException and its field errors
```

## 🧪 Testing

```bash
uv run pytest tests/model/engine/orchestrator/limit/credit -n 2
```

## 📖 Related documentation

- [Harness configuration](../../../../core/config/README.md), where `harness.yaml` and its `orchestrator` section are read.
- [Harness lifecycle](../../../../module/lifecycle/README.md), the other models of the harness, built the same way.
- [REQ-T06-09, one credit check shared by every session](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) and [D41](../../../../../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md).
- [S-F5-01, the progress report](../../../../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) and [UC-F5-04, running a ticket in waves](../../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).
- [D37, Pydantic models, layers and no class methods](../../../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) and [D38, kebab-case data names](../../../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md).

<p align="center"><sub>Part of <a href="../../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
