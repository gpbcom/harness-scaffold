🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D49 Nothing is written without the person's approval, nor into the engine's own repository

# 📜 D49 Nothing is written without the person's approval, nor into the engine's own repository

**Status:** ✅ decided by the owner on 2026-12-11

## 🗺️ Context

The owner asked that Harness-Scaffold may change a project's `.claude`, `.github` and Git hooks to fit its requirements, but never its own code, and never without the developer's explicit approval. Two gaps exist. [REQ-T07-06](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) (fourth acceptance criterion) writes the files with `--yes` or with no terminal, while [BR-F3-07](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) writes nothing with no terminal and no `--yes`. And nothing stops `hscaffold upgrade` or a pack update from rewriting the managed files of Harness-Scaffold's own repository.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **BR-F3-07 wins: with no terminal and no `--yes`, nothing is written. An agent never confirms for the person. The engine refuses its own repository unless a maintainer turns dogfooding on** | A pack update can never write unseen. Easier in a terminal than in a script, which must pass `--yes` |
| REQ-T07-06 wins: no terminal means consent | Easier in CI, but a pack update could write unseen |
| Leave it to the person's care | Nothing to build, but nothing protects the engine's own files |

## 🔑 Choice

- **(a) Nothing is written without the person's approval**, typed (`--yes`) or given in the chat. With `--yes`, files are written with no question. With no terminal and no `--yes`, the preview is printed naming `--yes`, nothing is written, and the exit code is 1. This is what the built `upgrade` already does (`src/hscaffold/module/lifecycle/upgrade/upgrade.py` says "Nothing written: no terminal to confirm"), so **the built behaviour does not change** ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). REQ-T07-06's fourth criterion is amended to match.
- **(b) An agent never confirms for the person.** A hook refuses an agent's `--yes` ([REQ-T08-07](../../03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)).
- **(c) The engine refuses to manage files in its own repository**, unless a maintainer turns dogfooding on, once P5 replaces the bootstrap harness ([BR-F3-09](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)).
- **(d) Changes that a project's requirements call for** (a hook for a new rule, a CI job for a new pack) come as one change set with its preview, never applied on their own ([REQ-T07-08](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)).

Workflow and rule pack updates go through the same preview.

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option.

## 🌱 Consequences

- New rules [BR-F3-08](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) (a, b and d) and [BR-F3-09](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md) (c). [BR-F3-07](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) links them.
- [📌 REQ-T07-06](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) is amended, and [REQ-T13-01](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) gains the guard of REQ-T08-07.
- [🎫 T3.30 of P3](../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md) builds it.
- It rules out a write on the strength of "no terminal", an agent's `--yes`, and the engine rewriting its own source tree by accident.

## 🔗 Related

[D15 Managed files plus overrides](d15-managed-files-plus-overrides.md), [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md), [T8 Credentials and safety](../../03-technical/t08-credentials-and-safety/README.md)

---

⬅️ [D48 Each ticket names its real prerequisites](d48-each-ticket-names-its-real-prerequisites.md) · ⬆️ [Up](README.md) · ➡️ [D50 Telemetry, opt-in and off by default](d50-telemetry-opt-in-and-off-by-default.md)
