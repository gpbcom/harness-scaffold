<p align="center">
  <h1 align="center">📐 <code>catalog/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The <b>catalogue models</b> are the <b>Pydantic</b> models of one provider's model catalogue: <b>ProviderCatalog</b>
  holds the tiers, the reasoning values and the models of a provider, <b>ModelEntry</b> describes one model and
  <b>ReasoningSetting</b> is the provider's own value for one reasoning level, as an adapter builds it from the catalogue. Every model is validated when it is
  built, and refuses what it cannot hold.
</p>

> [!NOTE]
> **Status:** the models exist, built by ticket `T5.16`. Their figures are the ones the catalogues of
> [`hscaffold.extension.catalog`](../../../extension/catalog/README.md) give, and a figure that is not known is `not-known`. The refresh of
> the catalogues from the providers, with the pinned versions, comes later, with ticket `T5.19`.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`hscaffold.model.extension.catalog` holds the data of the provider catalogues. The reader of the catalogues,
[`ProviderCatalogFile`](../../../extension/catalog/provider/provider.py), turns each YAML file into a `ProviderCatalog`, and the AI
coding tool adapters read their tiers, their levels and their models from it. The models only load and validate: they
never log, and an invalid value is refused with its own exception. The models follow the model rules of
[`hscaffold.model`](../../README.md) (Pydantic, no dataclass), and their enums live in one [`enums.py`](enums.py).

The package delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| One model catalogue per provider | [REQ-T05-10](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) |
| A missing capability is degraded and reported, never silently dropped | [REQ-T05-07](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The adapter interface, version 1 | [I-T05-01](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) |
| Each agent kind runs on its tier | [BR-F5-10](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| Workflows are provider-neutral data | [D43](../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) |
| v2 keeps today's behaviour and asks when in doubt | [D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

## 💼 Business logic

- **A catalogue names its tiers.** A provider maps the strong, mid and light tiers of [`AgentTier`](../adapter/ai/run/enums.py)
  to a model each, and every tier must name a model that the catalogue lists, so an agent is never sent to a model that
  is not there ([BR-F5-10](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
- **Reasoning has one kind per provider.** A provider sets its reasoning as an effort word, a reasoning effort or a
  thinking budget. Its three levels, `low`, `medium` and `high`, are all given, or none is when the provider has no
  setting at all (Cursor).
- **Unknown figures are written, not guessed.** A turn limit, a context size or a price may be `not-known`. A known
  figure must be a whole number of at least one (for turns and tokens), or a number of at least zero (for a price), so
  the engine can tell a known figure from a missing one ([REQ-T05-10](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).
- **A lack is reported.** A tool with no setting for a level is listed as a lack by `AiToolAdapter.lacks()` and `lacks_for(request)`, never dropped
  ([REQ-T05-07](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## ⚙️ How it works

```mermaid
classDiagram
    class ProviderCatalog {
        +str provider
        +str version
        +ReasoningKind reasoning_kind
        +Dict tiers
        +Dict reasoning
        +List models
    }
    class ModelEntry {
        +str name
        +int turn_limit
        +int context_tokens
        +float input_usd_per_token
        +float output_usd_per_token
    }
    class ReasoningSetting {
        +ReasoningLevel level
        +ReasoningKind kind
        +str value
    }
    class ReasoningKind {
        <<enumeration>>
        EFFORT
        REASONING_EFFORT
        THINKING_BUDGET
    }
    class ReasoningLevel {
        <<enumeration>>
        LOW
        MEDIUM
        HIGH
    }
    ProviderCatalog "1" --> "many" ModelEntry : models
    ProviderCatalog ..> ReasoningKind : reasoning_kind
    ProviderCatalog ..> ReasoningLevel : reasoning keys
    ReasoningSetting ..> ReasoningKind : kind
    ReasoningSetting ..> ReasoningLevel : level
```

1. **The catalogue.** [`ProviderCatalog`](provider/provider.py) holds the provider id (lower-case words joined by hyphens), the version, the optional reasoning kind,
   the tiers (a model name per `AgentTier`), the reasoning (the provider's value per `ReasoningLevel`) and the models. Its validators check each field, in the order of the file, and
   `validate_catalog`, run after them, checks the rules across fields: a tier names a model of the list, the reasoning
   is empty when there is no kind and full when there is one.
2. **The model.** [`ModelEntry`](entry/entry.py) holds the name and the four figures. The name is a non-empty string, stripped
   of its spaces, and each figure is either `not-known` (stored as `None`) or a value at or above its `_MIN` bound: `TURN_LIMIT_MIN` and
   `CONTEXT_TOKENS_MIN` for whole numbers, `PRICE_MIN` for prices. A `bool` is refused where a number is expected.
3. **The setting.** [`ReasoningSetting`](setting/setting.py) holds one level, its kind and the value the provider takes
   for it. The catalogue does not hold it: `AiToolAdapter.setting_for_reasoning` builds one from the catalogue's reasoning kind and the value of the level, and answers `None`, with a warning, when the catalogue has no kind or no value for the level. The level and the kind are the enums of [`enums.py`](enums.py), and the value is a non-empty string.
4. **The enums.** [`ReasoningKind`](enums.py) lists `effort`, `reasoning-effort` and `thinking-budget`, and
   [`ReasoningLevel`](enums.py) lists `low`, `medium` and `high`. Both are `StrEnum`s, `@unique`, and sorted by name in
   the file.
5. **The errors.** Each model has a base exception, `SEInvalidProviderCatalogException`, `SEInvalidModelEntryException`
   and `SEInvalidReasoningSettingException`, and a grouped file of its errors. Each rule raises its own, with the value
   and the rule in its message.

| Model | Exceptions, in `exception/` |
| --- | --- |
| `ProviderCatalog` | `SEProviderCatalogInvalidModels`, `SEProviderCatalogInvalidProvider`, `SEProviderCatalogInvalidReasoning`, `SEProviderCatalogInvalidReasoningKind`, `SEProviderCatalogInvalidTiers`, `SEProviderCatalogInvalidVersion`, `SEProviderCatalogReasoningMismatch`, `SEProviderCatalogTierWithoutModel` |
| `ModelEntry` | `SEModelEntryInvalidContextTokens`, `SEModelEntryInvalidName`, `SEModelEntryInvalidPrice`, `SEModelEntryInvalidTurnLimit` |
| `ReasoningSetting` | `SEReasoningSettingInvalidKind`, `SEReasoningSettingInvalidLevel`, `SEReasoningSettingInvalidValue` |

## 🕸️ Code graph

![graphify graph of src/hscaffold/model/extension/catalog](.graphify/graph.svg)

The graph has the three models at its centre, `ProviderCatalog`, `ModelEntry` and `ReasoningSetting`, and the two
enums beside them. Its god nodes are `ProviderCatalog` and `SEInvalidProviderCatalogException`, the base of the
provider errors. Redraw it with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/extension/catalog`.

## 📁 Structure

```text
src/hscaffold/model/extension/catalog/
├── README.md                                # This page
├── __init__.py                              # The package marker
├── enums.py                                 # ReasoningKind and ReasoningLevel
├── entry/
│   ├── __init__.py                          # The package marker
│   ├── entry.py                             # ModelEntry: a model and its figures
│   └── exception/
│       ├── __init__.py                      # Re-exports the model entry errors
│       └── model_entry_exceptions.py        # SEInvalidModelEntryException and its four subclasses
├── provider/
│   ├── __init__.py                          # The package marker
│   ├── provider.py                          # ProviderCatalog: the tiers, the reasoning and the models
│   └── exception/
│       ├── __init__.py                      # Re-exports the provider catalog errors
│       └── provider_catalog_exceptions.py   # SEInvalidProviderCatalogException and its subclasses
└── setting/
    ├── __init__.py                          # The package marker
    ├── setting.py                           # ReasoningSetting: the value of one level
    └── exception/
        ├── __init__.py                      # Re-exports the reasoning setting errors
        └── reasoning_setting_exceptions.py  # SEInvalidReasoningSettingException and its subclasses
```

## 🚀 Usage

```python
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog

catalog = ProviderCatalog.model_validate(data)
```

The models are built from the data of a catalogue file, which [`ProviderCatalogFile`](../../../extension/catalog/provider/provider.py)
reads. A caller that holds a validated catalogue reads its `tiers`, its `reasoning` and its `models` directly.

## ✅ Testing

The tests mirror the folder in [`tests/model/extension/catalog/`](../../../../../tests/model/extension/catalog/): `test_enums.py` for the enums,
and one folder per model with its `Test<Model>` class. The reader's tests are in
[`tests/extension/catalog/provider/`](../../../../../tests/extension/catalog/provider/). The contract checks of the catalogues are in
[`tests/contract/ai/catalog/`](../../../../../tests/contract/ai/catalog/).

## 📖 Related documentation

- [The catalogue reader and its data](../../../extension/catalog/README.md)
- [The models of the engine](../../README.md)
- [The contract suite](../../../../../tests/contract/README.md)
- [REQ-T05-10, one model catalogue per provider](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)

<p align="center">
  <sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, licensed under Apache-2.0.</sub>
</p>
