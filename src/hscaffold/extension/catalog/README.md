<p align="center">
  <h1 align="center">🗂️ <code>catalog/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-663399">
</p>

<p align="center">
  The <b>provider catalogue</b> is the one place where the engine learns which models an AI coding tool runs, which
  <b>tier</b> each model serves and how each reasoning <b>level</b> is set. Each provider has one <b>YAML file</b> in
  <code>data/</code>, read, parsed and validated by <b>ProviderCatalogFile</b>, so a new model or a changed setting
  never needs a change to the engine.
</p>

> [!NOTE]
> **Status:** the four first catalogues exist (Anthropic, Cursor, Google and OpenAI), built by ticket `T5.16`. Every
> turn limit, context size and price is **not known** for now, and is written as `not-known`. The pinned catalogues
> and the `hscaffold workflow update` command that refreshes them come later, with ticket `T5.19`.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`hscaffold.extension.catalog` reads the model catalogues. An AI coding tool adapter
([`adapter/ai/`](../adapter/ai/)) needs to know, for each agent tier, which model to ask for and how to set its
reasoning. The catalogue of the tool's provider answers both questions, and the adapter builds its headless command from
the answer. The catalogue is data, not code: it sits in YAML files under [`data/`](data/), and the models that describe
it live in [`hscaffold.model.extension.catalog`](../../model/extension/catalog/README.md).

The package delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| One model catalogue per provider | [REQ-T05-10](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) |
| A missing capability is degraded and reported, never silently dropped | [REQ-T05-07](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The adapter interface, version 1 | [I-T05-01](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) |
| Each agent kind runs on its tier | [BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| Workflows are provider-neutral data | [D43](../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) |
| v2 keeps today's behaviour and asks when in doubt | [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

The first four catalogues are:

| Provider | File | Reasoning kind | Models |
| --- | --- | --- | --- |
| Anthropic | [`anthropic.yaml`](data/anthropic.yaml) | `effort` | `opus`, `sonnet`, `haiku` |
| Cursor | [`cursor.yaml`](data/cursor.yaml) | none | `default` |
| Google | [`google.yaml`](data/google.yaml) | `thinking-budget` | `gemini-2.5-pro`, `gemini-2.5-flash`, `gemini-2.5-flash-lite` |
| OpenAI | [`openai.yaml`](data/openai.yaml) | `reasoning-effort` | `gpt-5-codex`, `gpt-5`, `gpt-5-codex-mini` |

## 💼 Business logic

- **One model per tier, per provider.** The strong tier is for planning and review, the mid tier for most coding and
  the light tier for simple checks. Each provider maps the three tiers to its own models, so a team changes the model
  of a tier in one file and not in the engine ([BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
- **Reasoning is a level, not a provider option.** The engine asks for `low`, `medium` or `high`. The catalogue
  translates the level into what the provider understands, such as an effort word or a thinking budget in tokens.
  Cursor has no reasoning setting, so it has no level to translate.
- **A figure that is not known is said so.** Turn limits, context sizes and prices are `not-known` until they are
  measured. The engine never invents them ([REQ-T05-10](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).
- **A missing setting is reported.** A tool that cannot take a level or a turn limit is listed as a lack through `lacks()` and `lacks_for(request)`,
  never silently dropped ([REQ-T05-07](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## ⚙️ How it works

An adapter asks the reader for the catalogue of its provider. [`ProviderCatalogFile`](provider/provider.py) finds the file,
reads it as UTF-8, parses it as YAML and validates it into a [`ProviderCatalog`](../../model/extension/catalog/provider/provider.py),
which the adapter then reads for its tiers, its levels and its models.

```mermaid
flowchart LR
    adapter[AI coding tool adapter] -->|read the provider| file[ProviderCatalogFile]
    file -->|path of provider.yaml| disk[(data/provider.yaml)]
    disk -->|text| file
    file -->|parsed and validated| catalog[ProviderCatalog]
    catalog -->|tier to model| adapter
    catalog -->|level to setting| adapter
```

1. **The folder.** [`ProviderCatalogFile`](provider/provider.py) reads from the packaged [`data/`](data/) folder, or from
   another folder given to its constructor. Each file is named `<provider>.yaml`, and its suffix is `.yaml`.
2. **The path.** `path(provider)` gives the file of a provider, and `providers()` lists the providers that have one, sorted.
   A missing folder lists no provider.
3. **The read.** `_read` reports a missing file as `SECatalogMissing` and a file that is a folder, cannot be read or is
   not UTF-8 as `SECatalogUnreadable`.
4. **The parse.** `_parse` reads the YAML text, and raises `SECatalogUnparsable` when it is not valid YAML.
5. **The validation.** `_validate` builds a `ProviderCatalog` from the data. The model refuses a provider id that is not
   lower-case words joined by hyphens, a version that is not a non-empty string (so `"1"`, never `1`), an unknown
   reasoning kind, tiers that are not exactly `strong`, `mid` and `light` each naming a model, a reasoning level other
   than `low`, `medium` or `high` (a number is kept as text, as with the `1024` of Google), and models with a repeated name. Across fields, a `reasoning` table without a `reasoning-kind`, a `reasoning-kind` without all three levels, and a tier that names a model absent from `models` are refused too. A failure, or a file that names another
   provider than its own name, raises `SECatalogInvalid` with the path and the cause, and the error keeps the original
   Pydantic error as its cause.
6. **The result.** `read(provider)` runs the four steps in order and returns the validated catalogue. Nothing of a file is
   ever logged, only its path and the type of an error.

The error family is in [`exception/catalog_errors.py`](exception/catalog_errors.py):

| Error | Raised when |
| --- | --- |
| `SECatalogError` | Base class of every error raised while reading a catalogue. Every one of the five exits with code `1` (`ExitCode.FAILURE`) |
| `SECatalogMissing` | The catalogue file of the provider does not exist |
| `SECatalogUnreadable` | The file is a folder, cannot be read or is not UTF-8 |
| `SECatalogUnparsable` | The text is not valid YAML |
| `SECatalogInvalid` | The data does not validate, or names another provider |

## 🕸️ Code graph

![graphify graph of src/hscaffold/extension/catalog](.graphify/graph.svg)

The graph is drawn from the code of this folder: the reader and the error family. Redraw it with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/catalog`.

## 📁 Structure

```text
catalog/
├── README.md              # This page
├── __init__.py            # The package marker
├── data/                  # One catalogue per provider, read at run time
│   ├── anthropic.yaml     # Opus, Sonnet and Haiku, with the effort levels
│   ├── cursor.yaml        # One default model, with no reasoning setting
│   ├── google.yaml        # Gemini 2.5 models, with the thinking budgets
│   └── openai.yaml        # GPT-5 models, with the reasoning efforts
├── exception/
│   ├── __init__.py        # Re-exports the catalogue errors
│   └── catalog_errors.py  # SECatalogError and its four subclasses
└── provider/
    ├── __init__.py        # The package marker
    └── provider.py        # ProviderCatalogFile: finds, reads, parses and validates a catalogue
```

## 🚀 Usage

```python
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier

catalog = ProviderCatalogFile().read("anthropic")
model = catalog.tiers[AgentTier.STRONG]
```

`ProviderCatalogFile(folder=...)` reads another folder, which the tests use with throw-away catalogues.

## 🔧 Configuration

The catalogues are the configuration. Each file holds:

| Key | Holds |
| --- | --- |
| `provider` | The id of the provider, which must match the file name |
| `version` | The version of the catalogue format, `"1"` |
| `reasoning-kind` | How the levels are set: `effort`, `reasoning-effort` or `thinking-budget`, or no key for none |
| `tiers` | The model of each tier: `strong`, `mid` and `light` |
| `reasoning` | The setting of each level: `low`, `medium` and `high` |
| `models` | Each model's `name`, `turn-limit`, `context-tokens`, `input-usd-per-token` and `output-usd-per-token`, `not-known` where unknown |

## ✅ Testing

The tests of the reader are in [`tests/extension/catalog/provider/`](../../../../tests/extension/catalog/provider/), which mirrors this folder: `test_file.py` reads valid, missing, unreadable, broken, refused and mismatched files from a temporary folder, checks that every refusal belongs to the `SECatalogError` family, and checks the four packaged catalogues (their tiers, reasoning levels, one entry per model, every figure not known) and that reading writes nothing to the packaged folder. The contract checks of the adapters against their catalogue (the catalogue of each adapter's provider, the model of each tier, the reasoning settings, the command built for every tier and level, and the lacks reported) are in [`tests/contract/ai/catalog/`](../../../../tests/contract/ai/catalog/).

## 📖 Related documentation

- [Models of the catalogue](../../model/extension/catalog/README.md)
- [The AI coding tool adapters](../adapter/ai/README.md)
- [The contract suite](../../../../tests/contract/README.md)
- [REQ-T05-10, one model catalogue per provider](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)

<p align="center">
  <sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, licensed under Apache-2.0.</sub>
</p>
