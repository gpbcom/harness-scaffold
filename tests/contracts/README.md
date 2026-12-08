<p align="center">
  <h1 align="center">🤝 <code>contracts/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  <b>The contract suite</b> holds the checks that every adapter and every language pack of a kind passes, first-party and
  third-party alike. It covers the <b>AI coding tool adapters</b>, one set of checks that an adapter for Claude Code,
  Codex, Cursor, Gemini or any other tool must pass before the harness trusts it, and the <b>language packs</b>, one set
  of checks that a pack for Python, TypeScript or any other language must pass before the engine uses it. The
  <b>key words</b> are in bold.
</p>

> [!NOTE]
> **Status:** the AI coding tool contract suite exists, built by ticket `T1.05` (`ai_adapters/`). The language pack
> contract suite exists too, built by ticket `T2.01` (`language_packs/`). The interview skill contract, built by
> ticket `T2.11` (`interview_skills/`), checks the `interview` skill that each AI coding tool receives. The other kinds of adapter come with their
> phases on the [roadmap](../../docs/specs/00-vision/roadmap/README.md).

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

`tests/contracts/` holds the contract tests of the adapters and of the language packs. An adapter is the piece of code
that lets the harness drive one AI coding tool, and a language pack is the piece that teaches the engine one language.
Every adapter subclasses `AiToolAdapter` ([`ai_tool.py`](../../src/hscaffold/adapters/ai/ai_tool.py)), and every pack
subclasses `LanguagePack` ([`language_pack.py`](../../src/hscaffold/packs/language_pack.py)). The contract suite runs
the same checks on each of them, so a new tool or a new language is accepted by the same rules as the others. The suite
is run by the test runner only: it is not shipped in the engine. It sits beside the tests of the packages it checks, and
it imports the engine but never the other way round.

| Delivers | Specification |
| --- | --- |
| One interface for every AI coding tool | [REQ-T05-01](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) |
| The adapter interface, version 1 | [I-T05-01](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) |
| Project and global scopes | [REQ-T05-06](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) |
| A missing capability is degraded and reported | [REQ-T05-07](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The installation scope of a file | [E-F3-03](../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) |
| A language is added by a pack, never by changing the engine | [REQ-T02-01](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) |
| The language pack interface | [I-T02-01](../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| Packs and adapters found through a registry | [REQ-T01-05](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |
| The registry of packs and adapters | [I-T01-03](../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) |
| Language packs, decision | [D3](../../docs/specs/06-decisions/product/d3-language-packs.md) |
| The interview skill is installed for each AI coding tool, at its paths | [UC-F11-01](../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) |
| The interview is a skill of the AI coding tool, not a program | [D30](../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |
| One question at a time, with the recommended option first | [BR-F11-04](../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) |
| Only the person answers: a proposal stays a proposal until chosen | [BR-F11-03](../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) |

## 💼 Business logic

The suite protects the company from an adapter or a language pack that would quietly damage its work. Each rule below is
checked for every adapter or pack, the fakes included.

- **Scopes are declared and honest.** An adapter declares each scope it uses, with the kinds of file it writes there,
  and its description lists the same scopes (REQ-T05-06).
- **Nothing escapes the root of its scope.** Every target path stays inside the root of its scope, with `/` as the
  separator on every system, so that the same adapter writes the same paths wherever it runs (REQ-T05-06,
  [Platforms](../../docs/specs/05-non-functional/platforms.md), NFR-PLAT-09).
- **A scope the tool does not support is refused, and writes nothing.** The refusal names the scope and the supported
  ones.
- **What belongs to one repository never goes to the global scope.** A repository-only kind of file is refused at global
  scope (BR-F3-05).
- **No capability is lost in silence.** Every capability is either implemented or listed in `lacks()`, with a
  replacement and a message, and never both (REQ-T05-07).
- **A headless run is always complete.** Each tier, and the read-only and the editing agent, gets a headless command with
  arguments, an environment, a working folder and stdin text. A tool with no headless mode says so by raising
  `SEAdapterHeadlessUnavailable`.
- **A missing tool is reported, never raised.** Without its executable, `check_available()` answers "not installed".
- **Reading writes nothing.** An empty folder holds no instruction file, and reading one does not create anything in it.
- **The interview skill reaches every tool at its paths.** Each AI coding tool of the table in
  [`test_interview_skill.py`](interview_skills/test_interview_skill.py) gets its `interview/SKILL.md` at the project or
  the global path it names (D30).
- **The skill is in the manifest, and the doctor finds no fault with it.** The generation lists the skill, every path
  exists, and `Doctor` reports each path `ok` and no `FAIL` anywhere.
- **The skill opens with its front matter and holds the rules of the interview.** Its text names `docs/INTERVIEW.md`,
  asks one question at a time, marks the `(Recommended)` and `(Proposed)` options, lets a topic be `not applicable`, and
  states that only the person answers (BR-F11-03, BR-F11-04).
- **The Claude Code skill names the question tool.** Its test checks that the skill text names the tool the agent uses
  to ask a question.
- **A language pack has every operation.** Each operation of `LanguagePack.OPERATIONS` is present, callable and not
  abstract, and the pack speaks an interface version the contract accepts (REQ-T02-01, I-T02-01).
- **A language pack answers the same way twice.** Two calls of each operation on the same input give equal answers.
- **A language pack's commands are complete.** Each declared toolchain has every command of `LanguagePack.COMMAND_NAMES`,
  each with arguments and a working folder, and an undeclared toolchain is refused with
  `SELanguagePackToolchainUnknownError`.
- **A language pack stays in its folders.** Its skeleton and its commands write nothing into the root folder, and every
  target of its skeleton stays inside the folders it was given.
- **A pack that is registered is found by its name.** A pack declared in the `hscaffold.language_packs` group is listed
  and loaded, and a pack missing an operation is refused by the registry, naming that operation (REQ-T01-05, I-T01-03).

## ⚙️ How it works

```mermaid
flowchart LR
    suite[Test classes] --> contract[AiAdapterContract]
    conftest[conftest.py] -->|parametrises adapter_class| suite
    registry[(Registry, kind ai-tool)] --> conftest
    fake[FakeAiToolAdapter] --> conftest
    silent[SilentAiToolAdapter] -.->|refused by the failure tests| contract
    project[ProjectOnlyAiToolAdapter] --> conftest
    contract -->|checks| adapter[AiToolAdapter]
    fake -->|subclasses| adapter
    silent -->|subclasses| fake
    project -->|subclasses| fake

    lp_suite[Test classes] --> lp_contract[LanguagePackContract]
    lp_conftest[conftest.py] -->|parametrises pack_class| lp_suite
    lp_registry[(Registry, group language_packs, LanguagePack.CONTRACT)] --> lp_conftest
    lp_fake[FakeLanguagePack] --> lp_conftest
    incomplete[IncompleteLanguagePack] -.->|builds a fake missing one operation| lp_contract
    lp_contract -->|checks| lp_pack[LanguagePack]
    lp_fake -->|subclasses| lp_pack

    skill_suite[Test classes] --> skill_conftest[conftest.py]
    skill_conftest -->|parametrises interview_case| skill_suite
    skill_suite -->|ScopeRender renders| skill_render[interview/SKILL.md per tool and scope]
    skill_render -->|Generation lists| skill_manifest[(Manifest)]
    skill_render -->|Doctor checks| skill_doctor[Doctor: ok, no fault]
```

1. **The adapters under test are collected.** `pytest_generate_tests` in
   [`conftest.py`](ai_adapters/conftest.py) runs every test that takes `adapter_class` once per adapter: the
   `FakeAiToolAdapter` first, then each adapter the `Registry` lists under the `ai-tool` kind.
2. **Each test calls one check.** [`test_ai_adapter_contract.py`](ai_adapters/test_ai_adapter_contract.py) holds one
   `TestAiAdapterContract` class with a test per rule. Each test hands the adapter to a `check_*` method of
   [`ai_adapter_contract.py`](ai_adapters/ai_adapter_contract.py) (`AiAdapterContract`).
3. **The checks raise on the first failure.** Each `check_*` method raises `AssertionError` with the adapter's ID and
   the problem, so the failing test names the adapter that broke the rule.
4. **The fixtures give each check its inputs.** `conftest.py` supplies the `HarnessConfig` of one project, an agent
   request builder, and a project and a home folder under `tmp_path`, so that no check writes into the working tree.
5. **The failure tests prove the checks bite.** [`test_ai_adapter_contract_failures.py`](ai_adapters/test_ai_adapter_contract_failures.py)
   feeds the contract the broken fakes, and each must fail with its own message.
6. **The language packs under test are collected.** `pytest_generate_tests` in
   [`language_packs/conftest.py`](language_packs/conftest.py) builds a `Registry` with `LanguagePack.CONTRACT` and runs
   every test that takes `pack_class` once for `FakeLanguagePack`, then once for each pack the registry lists under the
   `hscaffold.language_packs` group. One `LanguagePackContract` run therefore covers the fake and every registered pack.
7. **Each language pack check is one method.** [`language_pack_contract.py`](language_packs/language_pack_contract.py)
   (`LanguagePackContract`) has a `check_*` method per rule, and
   [`test_language_pack_contract.py`](language_packs/test_language_pack_contract.py) calls each of them on the pack class.
8. **A missing operation is named.** [`incomplete_language_pack.py`](language_packs/fakes/incomplete_language_pack.py)
   (`IncompleteLanguagePack`) builds a class from `FakeLanguagePack` that lacks exactly one operation, given by name, so
   that one builder stands in for every operation. The failure tests check that the suite names the missing operation.
9. **The entry point is tested.** [`test_language_pack_registration.py`](language_packs/test_language_pack_registration.py)
   installs a throw-away package that declares a pack in the `hscaffold.language_packs` group, and checks that the
   registry lists and loads it with `LanguagePack.CONTRACT`, and refuses a pack missing `scan`.
10. **The interview skill is collected per tool and scope.** [`conftest.py`](interview_skills/conftest.py)
   parametrises `interview_case` over six cases: Claude Code, Codex, Gemini and Cursor at project scope, and Claude
   Code and Gemini at global scope, each with its expected paths.
11. **The interview skill is rendered and checked.** [`test_interview_skill.py`](interview_skills/test_interview_skill.py)
   (`TestInterviewSkill`) renders each scope with `ScopeRender`, keeps the `interview/SKILL.md` files, and checks their
   paths, the manifest written by `Generation`, the `Doctor` diagnosis and the text of the skill. It runs on the real
   templates, with no fake.

### The fakes

The fakes are in [`ai_adapters/fakes/`](ai_adapters/fakes/) and [`language_packs/fakes/`](language_packs/fakes/). None of
them is a real tool or a real language, and each one exists for a test:

| Fake | Role |
| --- | --- |
| [`fake_ai_tool.py`](ai_adapters/fakes/fake_ai_tool.py) (`FakeAiToolAdapter`) | The reference adapter. It is correct, implements the capabilities it claims and lists the others in `lacks()`, and every adapter is checked against it too. |
| [`silent_ai_tool.py`](ai_adapters/fakes/silent_ai_tool.py) (`SilentAiToolAdapter`) | A broken adapter that neither implements a capability nor reports it lacking. The contract must refuse it. |
| [`project_only_ai_tool.py`](ai_adapters/fakes/project_only_ai_tool.py) (`ProjectOnlyAiToolAdapter`) | An adapter whose tool has only the project scope. The suite checks that it refuses the global scope without writing. |
| [`fake_language_pack.py`](language_packs/fakes/fake_language_pack.py) (`FakeLanguagePack`) | The reference language pack. It is correct, and it is checked against the contract before any real pack. |
| [`incomplete_language_pack.py`](language_packs/fakes/incomplete_language_pack.py) (`IncompleteLanguagePack`) | A builder of packs that miss one operation each, so the contract must name the missing operation. |

### Adding an adapter or a pack to the suite

A new adapter or pack joins the suite with no change to the tests:

1. Write it in its own folder: an adapter under `src/hscaffold/adapters/ai/<tool>/`, subclassing `AiToolAdapter`, with
   its `ID`; a pack under `src/hscaffold/packs/<name>/`, subclassing `LanguagePack`, with its `INTERFACE_VERSION`.
2. Register it: an adapter under the `ai-tool` kind of the `Registry`, a pack under the `hscaffold.language_packs` group
   of its package's entry points.
3. Run the suite. `conftest.py` parametrises every test over it, so its scopes, paths, capabilities, commands and
   operations are checked the first time.

## 🕸️ Code graph

![graphify graph of tests/contracts](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `AiAdapterContract` (18 edges),
`FakeAiToolAdapter` (17), `TestAiAdapterContract` (12), `TestAiAdapterContractFailures` (10) and the fixture
`an_agent_request()` (6); the [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/contracts
```

## 📁 Structure

```text
tests/contracts/
├── README.md                                   # This page
├── interview_skills/
│   ├── conftest.py                             # Parametrises interview_case over the six tool and scope cases
│   └── test_interview_skill.py                 # TestInterviewSkill: the skill's paths, manifest, doctor and text
├── ai_adapters/
│   ├── ai_adapter_contract.py                  # AiAdapterContract: the checks, one check_* per rule
│   ├── conftest.py                             # Parametrises adapter_class over the fakes and the registry
│   ├── test_ai_adapter_contract.py             # TestAiAdapterContract: runs every check on every adapter
│   ├── test_ai_adapter_contract_failures.py    # TestAiAdapterContractFailures: the broken fakes must fail
│   └── fakes/                                  # The reference, silent and project-only adapters
│       ├── fake_ai_tool.py
│       ├── silent_ai_tool.py
│       └── project_only_ai_tool.py
└── language_packs/
    ├── language_pack_contract.py               # LanguagePackContract: the checks, one check_* per rule
    ├── conftest.py                             # Parametrises pack_class over the fake and the registered packs
    ├── test_language_pack_contract.py          # TestLanguagePackContract: runs every check on every pack
    ├── test_language_pack_contract_failures.py # TestLanguagePackContractFailures: the broken packs must fail
    ├── test_language_pack_registration.py      # TestLanguagePackRegistration: the entry-point registration
    └── fakes/                                  # The reference pack and the builder of incomplete packs
        ├── fake_language_pack.py
        └── incomplete_language_pack.py
```

## 🚀 Usage

The suite runs with the other tests of the repository. To run it on its own, from the root of the repository:

```bash
uv run pytest tests/contracts -n 2
```

A failure names the adapter or the pack and the rule, for instance `Adapter 'claude-code': the global scope allows the
repository-only kind ...`, or `Language pack 'Without_scan': the operation 'scan' is missing.`, so the fix is in that
adapter or pack, never in the check.

## ✅ Testing

```bash
uv run pytest tests/contracts -n 2
```

The failure tests check the contract itself: a contract that passes a broken adapter or pack would be a gap in the suite,
not in the adapter.

## 📖 Related documentation

- [I-T05-01, the adapter interface](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [REQ-T05-01, one interface for every AI coding tool](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [REQ-T05-06, project and global scopes](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [REQ-T05-07, what a tool lacks is degraded and reported](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [E-F3-03, installation scope](../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [BR-F3-05, what belongs to one repository never goes to the global scope](../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [I-T02-01, the language pack interface](../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [REQ-T02-01, a language is added by a pack](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [I-T01-03, the registry of packs and adapters](../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [REQ-T01-05, packs and adapters found through a registry](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [D3, language packs](../../docs/specs/06-decisions/product/d3-language-packs.md)
- [Platforms](../../docs/specs/05-non-functional/platforms.md)
- [The adapters of the AI coding tools](../../src/hscaffold/adapters/ai/README.md)

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of SimpleERP's ticket harness · AGPL-3.0</sub></p>
