🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-05 Variants of a pack for other tools

# 📌 REQ-T02-05 Variants of a pack for other tools

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

Each language pack must offer its toolchains by name, its default first, and the engine must use the one chosen for each pack, asked by the wizard and saved in `harness.yaml` ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)). The first release builds the variants of D39: `poetry` for Python, `npm` and `jest` for TypeScript (Proposed).

## 💭 Why

[D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), which supersedes [D22](../../../06-decisions/product/d22-one-default-toolchain-per-pack.md): the owner asked that the choice of the tools be interactive and depend on the language packs chosen at start-up.

## ☑️ Acceptance criteria

1. Given the pack interface, when a pack is read, then it declares its default toolchain under a name (`default`) and may declare others under other names, each with its five commands.
2. Given a pack with only the default, when `harness.yaml` names no variant, then the default is used and nothing is asked.
3. Given a test pack with two toolchains, when `harness.yaml` selects the second, then the engine runs the second's commands and generates its files. A `languages` entry is a pack id, which takes the default toolchain, or `{id, toolchain}` ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
4. Given a variant name the pack does not declare, when the file is loaded, then it is refused with the declared names ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
5. Given the Python and TypeScript packs are chosen, when `hscaffold init` runs in a terminal, then the wizard asks, for each, which of its toolchains to use, shows the tools of each, and preselects `default` ([UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)).
6. Given a pack that declares one toolchain, when it is chosen, then the wizard asks nothing about its toolchain.
7. Given each toolchain the first-party packs declare, when its project is generated in a temporary folder, then its five commands pass on the empty project.

## 📊 Measure

Toolchains of the first-party packs whose generated project passes its five commands: all of them (5, Proposed). Contract tests for the declaration of a variant: 1 fake pack with two toolchains.

## 🚦 Priority

Must ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)).

## 🔗 Capabilities served

[T2](../../../03-technical/t02-language-packs/README.md), [F1](../../../02-functional/f01-project-setup/README.md), [F3](../../../02-functional/f03-harness-lifecycle/README.md) (adding a variant later is an upgrade).

## <a id="tests"></a>🧪 Tests

`tests/contract/` runs the suite on a fake pack with two toolchains and on a pack with one. The tests of each pack generate a project with each of its toolchains and run its commands; the wizard's tests answer the toolchain question with a scripted answer. Run on the three systems, in [P2](../../../00-vision/roadmap/phases/03-p2-language-packs-and-init.md) (T2.02, T2.03 and T2.05).

## ❓ Open questions

None.

---

⬅️ [REQ-T02-04 Several packs in one repository](req-t02-04-several-packs-in-one-repository.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T02-06 A generic language pack](req-t02-06-a-generic-language-pack.md)
