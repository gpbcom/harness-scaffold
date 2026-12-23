🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › 🧹 Maintainability

# 🎚️ Maintainability

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

1. **NFR-MAINT-01.** The engine's own code must follow SimpleERP's `AGENT.md`, enforced by convention tests that run in CI, so that a broken file fails before it is merged.
2. **NFR-MAINT-02.** A language, a Git host, a project-management tool or an AI coding tool must be added by a pack or an adapter found through the registry, never by a change to the engine: the engine holds no list of their names.
3. **NFR-MAINT-03.** Every interface must have a contract suite that runs on every pack and adapter, and an interface version, so that an unsupported version is refused with the versions needed.
4. **NFR-MAINT-04.** Every command must be a thin class that holds no logic and calls a module, with its logs on stderr, and every command has a second-run test.
5. **NFR-MAINT-05.** Tests must prefer real things to mocks: stand-in tools make no network call, every model has its round-trip test, and every field of every model has a test that refuses a bad value and one that accepts a good one.
6. **NFR-MAINT-06.** Data must not be hard-coded: lists come from the registry and from catalogues at run time, and a new module or pack appears with no change to the wizard.
7. **NFR-MAINT-07.** What the tool generates must be upgradable: managed files are rewritten by `upgrade`, a team's changes live in the overrides folder, and a hand edit of a managed file is found by the drift check in CI.
8. **NFR-MAINT-08.** The documentation must stay true: every folder has a README in the shape of the root one, the user manual and the technical documentation are published at each release, and the guides to write a pack or an adapter are tested by building the throw-away one they describe.
9. **NFR-MAINT-09.** The versions of the tools that an adapter or a pack was written for must be named and checked by the doctor, so that a change in an AI coding tool or a host API is found by a failing check and not by a user.
10. **NFR-MAINT-10.** What V2 adds must keep today's behaviour by default: every new key is optional and defaults to today's behaviour, and a new check never refuses, blocks or rewrites, nor changes an exit code that today's behaviour gives, but asks a clarification question ([D47](../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)), the one exception being a verified assignee ([D44](../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## 💭 Why

The tool is meant to outlive its first four AI coding tools and its first two languages ([D3](../06-decisions/product/d3-language-packs.md), [D21](../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)). Adding Go, GitLab-like hosts or a fifth AI tool must be a package, and the engine written with the rules that its Python pack ships proves them ([REQ-T01-05](../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [REQ-T01-06](../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md), [REQ-T02-01](../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [REQ-T05-01](../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)). AI tools change their command lines often, so contract suites and the doctor's version check make a break visible ([UC-F3-05](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)). SimpleERP will move onto the engine, so a regression costs two projects ([D26](../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)).

## ☑️ Acceptance criteria

1. (NFR-MAINT-01) Given a file with two classes, a folder with six Python files, a method outside its banner or an async method before a sync one, when `pytest tests/convention` runs, then each fails once, named ([REQ-T01-06](../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
2. (NFR-MAINT-01) Given a new package under `src/hscaffold/`, when the conventions run, then they cover it with no change to the tests ([REQ-T01-06](../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
3. (NFR-MAINT-02) Given a throw-away package that declares an entry point, when it is installed, then `hscaffold` lists it and the wizard offers it, with no change to the engine ([REQ-T01-05](../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
4. (NFR-MAINT-02) Given the engine's source, when names of packs and adapters are searched outside the adapters and the tests, then none is found ([REQ-T05-01](../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), [REQ-T02-01](../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
5. (NFR-MAINT-03) Given each first-party pack and adapter, when the contract suite runs, then every one passes on the three systems ([I-T02-01](../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T05-01](../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [I-T03-01](../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).
6. (NFR-MAINT-03) Given an adapter whose interface version is not supported, when it loads, then it is refused with the versions it needs and the engine speaks ([I-T01-03](../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
7. (NFR-MAINT-04) Given a new command, when it is added without a second-run test, then the ticket is not done ([REQ-T01-03](../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
8. (NFR-MAINT-05) Given each model, when its tests are listed, then it has defaults, full valid construction, a refusal of bad values, a refusal of unknown keys and a round trip ([REQ-T01-02](../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
9. (NFR-MAINT-06) Given a new module that declares its description, when the wizard runs, then it lists it with no change to the wizard ([UC-F1-05](../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), [UC-F1-02](../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)).
10. (NFR-MAINT-07) Given a managed file edited by hand, when CI runs the drift check, then the job fails and names the file ([UC-F3-04](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [REQ-T07-04](../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)).
11. (NFR-MAINT-07) Given an override and a new engine version, when `upgrade` runs, then the managed files are rewritten and the override is kept ([UC-F3-01](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [REQ-T07-03](../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
12. (NFR-MAINT-08) Given a folder of the repository, when `hscaffold` documentation checks run, then every folder has a README of the shape of the root one ([REQ-T11-01](../03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [REQ-T11-04](../03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md)).
13. (NFR-MAINT-08) Given the guide to write an adapter, when its steps are followed on a throw-away package, then the contract suite passes ([REQ-T11-05](../03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)).
14. (NFR-MAINT-09) Given a tool whose installed version is not the one an adapter names, when `doctor` runs, then it reports the version found and the version expected ([UC-F3-05](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)).
15. (NFR-MAINT-10) Given a project whose `harness.yaml` holds none of the keys of V2, when a V2 ticket is merged, then every test that passed before it passes unchanged, and the commands give the same output and the same exit codes ([D47](../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
16. (NFR-MAINT-10) Given a specification page with a vague word, a term missing from the glossary or two contradicting values, when `spec check` runs, then the finding is a clarification question or, with no terminal, a warning, and the exit code is the one the run had without the check ([BR-F4-08](../02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## <a id="measure"></a>📊 Measure

Rules of `AGENT.md` with a convention test and a broken fixture: all that a test can judge. Violations on the main branch: 0. Names of packs and adapters in the engine's code: 0. Adapters and packs passing their contract suite: all, on the three systems. Commands with a second-run test: all. Fields with a good-value and a bad-value test: 100 percent. Folders with a README that passes its check: all. Tests that passed before a V2 ticket and fail after it: 0. Exit codes changed by a new check: 0.

## 🚦 Priority

Must for NFR-MAINT-01, 02, 03, 04, 05, 07 and 10. Should for NFR-MAINT-06, 08 and 09.

## 🔗 Capabilities served

[T1](../03-technical/t01-engine-core/README.md), [T2](../03-technical/t02-language-packs/README.md), [T3](../03-technical/t03-git-host-adapters/README.md), [T4](../03-technical/t04-project-management-adapters/README.md), [T5](../03-technical/t05-ai-coding-tool-adapters/README.md), [T7](../03-technical/t07-templates-and-managed-files/README.md), [T11](../03-technical/t11-documentation/README.md), [F3](../02-functional/f03-harness-lifecycle/README.md), [F4](../02-functional/f04-specifications/README.md), [F7](../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

`tests/convention/` runs on the repository and on broken fixtures ([P0](../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.02). `tests/contract/` runs on every registered pack and adapter. `tests/extension/registry/` installs a throw-away package. The existing tests run unchanged after every V2 ticket. The documentation job builds the guides' examples. All run on the three systems.

## ❓ Open questions

[D34](../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (the bootstrap harness that enforces the rules while the engine is built), [D47](../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (the compatibility rule of V2).

---

⬅️ [Performance](performance.md) · ⬆️ [Up](README.md) · ➡️ [Licences of dependencies](licences-of-dependencies.md)
