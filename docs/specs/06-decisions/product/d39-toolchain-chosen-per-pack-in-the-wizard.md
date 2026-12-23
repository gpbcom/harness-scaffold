🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D39 The toolchain of each language pack is chosen in the wizard

# 📜 D39 The toolchain of each language pack is chosen in the wizard

**Status:** ✅ decided by the owner on 2026-12-08, superseding [D22](d22-one-default-toolchain-per-pack.md)

## 🗺️ Context

[D22](d22-one-default-toolchain-per-pack.md) gave each language pack one default toolchain in the first release, and left variants for later ([REQ-T02-05](../../03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), a "Could"). While P2 was being planned, the owner asked that the choice of the tools be interactive and depend on the language packs chosen at start-up: "The choices of the tools MUST be interactive and depends on the language(s) pack choosen by the user at start-up."

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Named toolchains per pack, one asked per chosen pack** | Each pack declares its toolchains by name, its default first; after the languages step, the wizard asks, for each chosen pack, which toolchain to use. The interface of T2.01 (`describe().toolchains`, `commands(toolchain)`) holds it as it is. Each toolchain a pack offers is tested |
| One question per tool (package manager, linter, test runner...) | The finest choice, but every combination of a pack's tools must generate a working project, and the pack interface changes |
| Keep D22, variants later | Nothing more to test in the first release, but the owner's request is not met |

## <a id="choice"></a>🔑 Choice

Each language pack declares one or more named toolchains, its default first, each a whole set of tools with its five commands. In `hscaffold init`, once the languages are chosen, the wizard asks for each chosen pack which of its toolchains to use, the default preselected, and shows the tools of each. A pack that declares one toolchain is not asked about. The answer is saved in `harness.yaml`, as the entry `{id, toolchain}` of `languages`, and a replay with `--config` asks nothing.

The first release ships these toolchains (Proposed, from the examples of REQ-T02-05):

| Pack | Toolchain | Tools |
|---|---|---|
| `python` | `default` | uv, ruff, mypy, pytest |
| `python` | `poetry` | Poetry, ruff, mypy, pytest |
| `typescript` | `default` | pnpm, Vite, ESLint, Prettier, Vitest, Playwright |
| `typescript` | `npm` | npm, Vite, ESLint, Prettier, Vitest, Playwright |
| `typescript` | `jest` | pnpm, Vite, ESLint, Prettier, Jest, Playwright |

## 🖋️ Decided by

The owner, on 2026-12-08, in `IDEAS.md` and in the answer "In P2, now" to the question of where the interactive choice goes.

## 🌱 Consequences

- [📜 D22](d22-one-default-toolchain-per-pack.md) is superseded: the default toolchain stays the first one offered, and the others are built in P2.
- [📌 REQ-T02-05](../../03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) becomes a "Must" of the first release, and the Python and TypeScript packs ([REQ-T02-02](../../03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](../../03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)) declare the toolchains above.
- The languages step of the wizard ([UC-F1-02](../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [S-F1-02](../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)) asks for the toolchain of each chosen pack.
- The `languages` entry `{id, toolchain}` reaches the schema of `harness.yaml` ([I-T01-02](../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)) and a pack's skeleton follows the chosen toolchain ([I-T02-01](../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
- T2.02, T2.03 and T2.05 of [P2](../../00-vision/roadmap/phases/03-p2-language-packs-and-init.md) are planned again, then T2.06 (the model takes the entry and it is written), T2.07 (each pack generated with its toolchain) and T2.08 (the replay keeps it).

## 🔗 Related

[D3 Language packs](d3-language-packs.md), [D12 Wizard and configuration file, equal paths](d12-wizard-and-configuration-file.md), [T2 Language packs](../../03-technical/t02-language-packs/README.md), [E-F1-01](../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)

---

⬅️ [D33 As many tickets at once as allowed, the cap set by the team](d33-as-many-tickets-at-once-as-allowed.md) · ⬆️ [Up](README.md) · ➡️ [D40 Every harness command is a skill called from the chat](d40-every-harness-command-is-a-skill.md)
