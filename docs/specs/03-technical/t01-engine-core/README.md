🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › ⚙️ T1 Engine core

# ⚙️ T1 Engine core

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P0 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

The installable Python package of Harness-Scaffold (D2): the `hscaffold` command line on Typer, the `harness.yaml` model and its validation, the registry through which language packs and adapters, first-party or third-party, are found, the logging and the error messages. Packs and model catalogues also come from a Git repository, versioned, signed and pinned ([REQ-T01-07](../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)), and telemetry is opt-in and off by default ([REQ-T01-08](../../03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)). Its own code follows the source project's `AGENT.md` (D21).

## 🔗 Used by

[F1 Project setup](../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../02-functional/f04-specifications/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md), [F8 QA persona fleet](../../02-functional/f08-qa-persona-fleet/README.md), [F9 Team collaboration](../../02-functional/f09-team-collaboration/README.md), [F10 UI mock-ups and screenshots](../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)

## 📜 Decisions

[D1](../../06-decisions/vision/d1-engine-plus-generated-configuration.md), [D2](../../06-decisions/vision/d2-python-with-rich-and-typer.md), [D21](../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D47](../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D50](../../06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [D59](../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), [D66](../../06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |
| 🔌 |  | [Interfaces](interfaces/README.md) | ✅ |

---

⬆️ [Up](../README.md) · ➡️ [T2 Language packs](../t02-language-packs/README.md)
