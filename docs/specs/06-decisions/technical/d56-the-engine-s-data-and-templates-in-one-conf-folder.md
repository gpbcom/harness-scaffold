🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D56 The engine's data and templates in one conf folder

# 📜 D56 The engine's data and templates in one conf folder

**Status:** ✅ decided by the owner on 2026-12-14 and 2026-12-17

## 🗺️ Context

The engine's data had spread over the source tree: YAML catalogues beside the packs and adapters, the logging set in
code, and templates in a `templates/` folder under each pack and adapter. Several YAML and Markdown files sat among the
Python modules, and nothing said where a new file of data had to go. The owner asked, on 2026-12-14 and again on
2026-12-17, for one file of the engine's data, one file of logging and one folder of templates, with no other data
among the code.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **One `app.yaml` with a section per catalogue, `logger.yaml`, and every template in `conf/templates/<owner>/`** | One place to read and change the engine's data, and a test can refuse any other file. A catalogue that grows large stays in one file |
| Keep each catalogue beside the module that reads it | The data sits next to its code, but the source tree holds YAML and Markdown, and a reader must search for it |
| One YAML file per catalogue in `conf/`, with no section | Each catalogue is a small file, but the number of files grows with each pack and adapter, and the engine's data is spread again |

## 🔑 Choice

**One `app.yaml` and one `logger.yaml`, under `src/hscaffold/conf/`.**

- **`app.yaml`** holds every catalogue the engine reads, one top-level section per catalogue (for example
  `interview-coverage.<project>`). The engine merges it at start, so no YAML file is read from a Python module.
- **`logger.yaml`** holds the logging: the console on stderr and the file in the user's log folder
  ([REQ-T01-04](../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
- **`templates/<owner>/`** holds every shipped template. `<owner>` is the id of the pack or adapter that renders it, and
  the templates of a first-party pack or adapter are no longer kept beside its module.

**Data-placement rule.** Under `src/hscaffold/`, the only files that are not Python are the files of `conf/`, and the
`README.md` of each folder. No other YAML and no other Markdown file sits in the source tree. The rule `data-placement`
of the harness holds it.

**A third party keeps its own files beside its module.** A pack or an adapter from another package keeps its templates,
and any YAML or Markdown it needs, in its own folder beside its module. The engine does not read them from `conf/`.

## 🖋️ Decided by

The owner, on 2026-12-14 and 2026-12-17: the request for one `app.yaml`, one `logger.yaml` and the templates in one
folder, and the exception for third-party packs and adapters.

## 🌱 Consequences

- The [repository layout](../../03-technical/repository-layout.md) shows `conf/` in the tree, and the packs and adapters
  no longer hold a `templates/` folder.
- The pages of the interfaces ([I-T02-01](../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
  [I-T05-01](../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
  [I-T07-01](../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md))
  and the requirements [REQ-T01-04](../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)
  and [REQ-T07-01](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
  say where the data and the templates are.
- The coverage of the source project's technical topics is the section `interview-coverage.<project>` of `app.yaml`, and no
  longer a file beside the interview module ([E-F11-05](../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md)).
- A template's metadata of a first-party pack or adapter is a section of `app.yaml`. A third party's is a file beside its
  module.
- The next free number was taken, as the coverage page already names the number before this one for a topic of
  the source project ("How users get an account"), so this decision takes the one after it.
- It rules out a YAML or a Markdown file in the source tree that is not in `conf/`, and a template folder beside a
  first-party pack or adapter.

## 🔗 Related

[D34 A bootstrap harness copied from the source project's](d34-bootstrap-harness-copied-from-simpleerp.md),
[D38 Data names in kebab-case, Python names in snake_case](d38-kebab-case-data-names.md),
[D54 The engine's code in layers, and one class per entity or action](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md),
[the repository layout](../../03-technical/repository-layout.md)

---

⬅️ [D54 The engine's code in layers, and one class per entity or action](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) · ⬆️ [Up](README.md) · ➡️ [D59 One path for every one-off agent call](d59-one-path-for-every-one-off-agent-call.md)
