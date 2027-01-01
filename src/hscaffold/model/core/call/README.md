<p align="center">
  <h1 align="center">📐 <code>model/core/call/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The retry policies of the call guards</b>: a <b>RetryPolicy</b> says how often a call is tried, after which waits and for
  which errors, and a <b>RetryPolicyCatalog</b> holds the policy of each key of the <code>call-retry</code> section. Every
  field is <b>checked on load</b>, so that a wrong policy is refused by name before any call is made.
</p>

> [!NOTE]
> **Status:** T9.16 writes `RetryPolicy`, `RetryPolicyCatalog` and their exceptions, the models the guards of
> [`core/call/`](../../../core/call/README.md) read. The models only validate and never log: the guards log. They are read by
> `RetryPolicyFile`, and the shipped values are those of [`conf/app.yaml`](../../../conf/app.yaml).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the models of the retry policies, in the `model` layer of the `hscaffold` package, which imports only
`hscaffold.model` and `hscaffold.core.exception`, and never logs. The models are Pydantic models, as the decision of the
engine requires ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).
They are read by [`core/call/`](../../../core/call/README.md), which applies them, and they are in the same layer as the
models of the other `core` folders, such as [`model/core/config/`](../config/README.md).

The folder sits in the `hscaffold` package of the [repository layout](../../../../../docs/specs/03-technical/repository-layout.md),
and delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| A retry policy: its attempts, its waits, its factor and the errors it retries | [REQ-T01-09](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) |
| The policy of each key, with the default of each family | [D56](../../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) |
| The defaults keep today's behaviour | [D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

## 💼 Business logic

- **A policy is checked before it is used.** A bad number, a bad list of errors or a wait longer than its maximum is refused
  with its field named and its bounds given, so that a person fixes the file rather than a failed call
  ([REQ-T01-09](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- **Every family has a default.** `agent.default` and `http.default` must exist, so a call with an unknown name still has a
  policy, and the engine keeps today's behaviour when a team names nothing ([D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **A policy holds no secret.** It holds counts, times and class names only ([REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    section[(call-retry in app.yaml)] -->|mapping| catalog[RetryPolicyCatalog]
    catalog -->|one entry per key| entry[RetryPolicyEntry]
    entry -->|key and policy| policy[RetryPolicy]
    catalog -->|key missing| default[agent.default or http.default]
    policy -->|retries and wait_for| guard[the call guards of core/call]
```

1. **The catalogue is validated.** [`RetryPolicyCatalog`](catalog/catalog.py) checks that the section is a mapping with at
   least one entry, that each key matches `agent.<name>` or `http.<name>`, with the name in kebab-case, and that both
   defaults are present. Each entry is then validated as a [`RetryPolicy`](policy/policy.py) and held as a
   [`RetryPolicyEntry`](entry/entry.py), a pair of its `key` and its `policy`. The catalogue's `policies` field is a list
   of these entries, in the order read, and not a mapping: the section keeps its shape in `app.yaml`, and the catalogue
   serialises the list back to a mapping of keys to policies.
2. **Each policy is checked field by field.** Each field has a validator that raises its own error, as the
   [configuration below](#-configuration) lists, and a check across fields refuses a `wait-s` above its `wait-s-max`.
3. **A key gives its policy.** `policy(key)` returns the entry of the key, or the entry of its family's default when the key
   has none. A key of no family is refused.
4. **The policy answers two questions.** `retries(error)` says whether an error is one of the `retried` classes, by its
   class and its parents. `wait_for(retries_made, asked_s)` gives the wait: `wait-s` multiplied by `factor` for each retry
   made, or the wait the error asks for, and never more than `wait-s-max`.

The models hold the rules and never call a function, log or read a file: the reader is [`RetryPolicyFile`](../../../core/call/policy/file.py).

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
src/hscaffold/model/core/call/
├── __init__.py                       # The package of the retry policy models
├── policy/                           # The retry policy of one key
│   ├── __init__.py
│   ├── policy.py                     # RetryPolicy, with its fields, validators and two answers
│   └── exception/                    # The SEInvalidRetryPolicyException family
│       ├── __init__.py               # Re-exports the exceptions of the policy
│       └── retry_policy_exceptions.py # The errors of each field of a policy
├── entry/                            # The pair of a key and its policy, one entry of the catalogue
│   ├── __init__.py
│   ├── entry.py                      # RetryPolicyEntry, the key and the policy of one entry
│   └── exception/                    # The refusals of an entry
│       ├── __init__.py
│       └── retry_policy_entry_exceptions.py # The errors of the key and the policy of an entry
└── catalog/                          # The catalogue of the policies of the section
    ├── __init__.py
    ├── catalog.py                    # RetryPolicyCatalog, the keys and the defaults
    └── exception/                    # The SEInvalidRetryPolicyCatalogException family
        ├── __init__.py               # Re-exports the exceptions of the catalogue
        └── retry_policy_catalog_exceptions.py # The errors of the catalogue
```

## 🔧 Configuration

The `call-retry` section of [`conf/app.yaml`](../../../conf/app.yaml) is the data of these models. Each entry is a key of the
form `agent.<name>` or `http.<name>`, and holds these fields:

| Field (key in YAML) | Default | Bounds | Meaning |
| --- | --- | --- | --- |
| `attempts` | `1` | an integer in `ATTEMPTS_MIN` (1) to `ATTEMPTS_MAX` (10) | The calls made at most, the first included |
| `wait-s` | `0.0` | a number in `WAIT_S_MIN` (0.0) to `WAIT_S_MAX` (3600.0) | The first wait, in seconds |
| `factor` | `1.0` | a number in `FACTOR_MIN` (1.0) to `FACTOR_MAX` (10.0) | What each wait is multiplied by |
| `wait-s-max` | `0.0` | a number in `MAX_WAIT_S_MIN` (0.0) to `MAX_WAIT_S_MAX` (3600.0) | The longest wait, in seconds, which `wait-s` may not exceed |
| `retried` | `[]` | a list of distinct class names, each matching `SE[A-Za-z0-9]+` | The errors that are retried |

A `bool` is refused where a number is expected, and an unknown key is refused. The shipped entries are:

| Key | `attempts` | `wait-s` | `factor` | `wait-s-max` | `retried` |
| --- | --- | --- | --- | --- | --- |
| `agent.default` | 2 | 0.0 | 1.0 | 0.0 | `SEAdapterOutputUnreadable`, `SEAgentOutputUnreadable` |
| `http.default` | 4 | 1.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |

The `call-retry` section keeps its shape: a mapping of keys to policies, as above. In memory the catalogue holds a list of
`RetryPolicyEntry` models, one per key, so the section is read the same way and no key is repeated.

The catalogue's keys are `agent.<name>` or `http.<name>`, the name in kebab-case, and both `agent.default` and `http.default` are
required.

### The errors

| Error | Raised when |
| --- | --- |
| `SEInvalidRetryPolicyException` | The base class of every error of a policy |
| `SERetryPolicyInvalidAttempts` | `attempts` is not an integer in its bounds |
| `SERetryPolicyInvalidWaitS` | `wait-s` is not a number in its bounds |
| `SERetryPolicyInvalidFactor` | `factor` is not a number in its bounds |
| `SERetryPolicyInvalidWaitSMax` | `wait-s-max` is not a number in its bounds |
| `SERetryPolicyInvalidRetried` | `retried` is not a list of distinct class names starting with `SE` |
| `SERetryPolicyWaitAboveMax` | `wait-s` is above `wait-s-max` |
| `SEInvalidRetryPolicyCatalogException` | The base class of every error of the catalogue |
| `SERetryPolicyCatalogInvalidPolicies` | The section is not a mapping, or holds no entry |
| `SERetryPolicyCatalogInvalidKey` | A key is not `agent.<name>` or `http.<name>` |
| `SERetryPolicyCatalogInvalidEntry` | An entry is not a valid policy, and names the field that failed |
| `SERetryPolicyCatalogMissingDefault` | `agent.default` or `http.default` is absent |

The errors are in [`policy/exception/`](policy/exception/retry_policy_exceptions.py) and
[`catalog/exception/`](catalog/exception/retry_policy_catalog_exceptions.py), and the reader turns them into
`SECallPolicyInvalid` of [`core/call/`](../../../core/call/README.md).

## ✅ Testing

```bash
uv run pytest tests/model/core/call -n 2
```

The tests are in [`tests/model/core/call/`](../../../../../tests/model/core/call/): one folder for the catalogue, and one file for
the policy, which tests each field's bounds and its round trip.

## 📖 Related documentation

- [`core/call/`, the guards that apply these policies](../../../core/call/README.md).
- [`conf/`, the configuration folder with the `call-retry` section](../../../conf/README.md).
- [`model/core/config/`, the models of `harness.yaml`](../config/README.md).
- [REQ-T01-09, the errors and retries through the ParamSpec decorators of core](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md).
- [D56, the engine's data and templates in one conf folder](../../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
