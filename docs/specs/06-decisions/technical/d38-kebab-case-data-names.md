🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D38 Data names in kebab-case, Python names in snake_case

# 📜 D38 Data names in kebab-case, Python names in snake_case

**Status:** ✅ decided by the owner on 2026-12-04

## 🗺️ Context

The specifications and the first runs of T0.06 and T0.07 wrote the names that are data with underscores: the keys of `harness.yaml` (`project_management`, `ai_tools`, `main_branch`) and enum values such as `claude_code`, `github_projects` and `language_pack`. Watching the run, the owner asked for no underscore in strings, file names and enum values: `ai_tool` becomes `ai-tool`. Python itself needs underscores in its identifiers and in the names of the modules and packages it imports.

## ⚖️ Options

- Where the rule applies: every name that is data (enum values, the keys of the files the engine reads and writes, other string values, the names of files that are not Python), or the enum values only.
- The keys of `harness.yaml`: kebab-case, read through an alias of each Pydantic field, or unchanged.
- The tickets that were running: stopped and planned again, or corrected by hand at their code-review stop.

## 🔑 Choice

Every name that is data is written in kebab-case: enum values, the keys of `harness.yaml` and of every other file the engine reads or writes, identifiers and other string values, and the names of files and folders that are not Python. Python identifiers, the names of Python modules and packages, and the names a third party defines (a GitHub event, a tool's setting, an environment variable) keep their own form. A Pydantic field keeps its snake_case name, and its key in a file is the kebab-case alias that the models' base class generates.

## 🖋️ Decided by

The owner, on 2026-12-04, during the runs of T0.06 and T0.07: data names, keys and other files, Python names excepted; kebab-case keys in `harness.yaml`; both tickets corrected by hand before the owner's code review.

## 🌱 Consequences

- The specifications name every key and value in kebab-case ([I-T01-02](../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [I-T01-03](../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) and the pages that cite them).
- A convention test, `kebab-case-data`, refuses an underscore in an enum value and in the name of a file of `src/` or `tests/` that is not Python.
- An entry-point group is a name the packaging standard defines: identifiers separated by dots (`python-entrypoint-group`), which uv_build and setuptools enforce. So a registry group is the kind's value with underscores for its hyphens, `hscaffold.ai_tools` for `ai-tool` (owner, 2026-12-06, after T1.06's build refused `hscaffold.ai-tools`).
- T0.06's models read and write kebab-case keys through an alias generator on their base class, and both tickets' enum values are kebab-case.

## 🔗 Related

[D37 Pydantic models in one models package, in layers, with no class methods](d37-pydantic-models-layers-and-no-classmethods.md), [I-T01-02](../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [REQ-T01-06](../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)

---

⬅️ [D37 Pydantic models in one models package, in layers, with no class methods](d37-pydantic-models-layers-and-no-classmethods.md) · ⬆️ [Up](README.md) · ➡️ [D41 One credit check shared by every session](d41-one-credit-check-shared-by-every-session.md)
