🏠 [Harness-Scaffold specifications](../README.md) › ⚙️ [Technical capabilities](README.md) › 🗂️ Repository layout

# 🗂️ Repository layout

**Status:** ✅ specified

## 📑 Summary

The layout of the `harness-scaffold` repository. One installable package, `hscaffold`, holds the engine,
the first-party language packs and the adapters; first-party packs and adapters register through the same entry
points a third-party package uses ([REQ-T01-05](t01-engine-core/README.md)), so the plugin interface is proven on them.
The code follows the source project's `AGENT.md` ([D21](../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)):
one class per file, at most five Python files per folder, sub-folders by entity.

## <a id="tree"></a>🗂️ Tree

```text
harness-scaffold/
├── pyproject.toml, uv.lock          # the uv project, the entry points of the first-party packs and adapters
├── src/hscaffold/                   # in layers, each using only the ones below it (D54)
│   ├── command/                     # one Typer command class per command: init, adopt, upgrade, doctor, uninstall,
│   │                                #   spec, rule, ticket, board, release, qa, hook (T1)
│   ├── module/                      # the features
│   │   ├── setup/                   # init: wizard, checks, summary, generation, replay, resume, interview (F1)
│   │   ├── adoption/                # adopt: scan, extraction, inference, review (F2)
│   │   ├── lifecycle/               # upgrade, scopes, doctor, uninstall (F3)
│   │   ├── spec/                    # specifications and retro-specs (F4)
│   │   ├── ticket/                  # tickets: open, plan, run, verify, review, finish (F5)
│   │   ├── board/                   # board, GitFlow and release (F6)
│   │   ├── rule/                    # rules, enforcement, hooks, efficiency (F7)
│   │   └── qa/                      # QA persona fleet (F8)
│   ├── engine/                      # what runs and writes
│   │   ├── managed/                 # templates, rendering, manifest, overrides, drift (T7)
│   │   └── orchestrator/            # runs (run/), worktrees and hand-offs (worktree/), limits (limit/) (T6)
│   ├── extension/                   # what can be plugged in
│   │   ├── registry/                # discovery of packs and adapters through entry points (T1)
│   │   ├── catalog/                 # the providers, their models and their tiers
│   │   ├── pack/{python,typescript}/                          # the language packs, their templates in conf/templates/ (T2)
│   │   └── adapter/
│   │       ├── git/{github,gitlab,bitbucket,plain}/           # T3
│   │       ├── pm/{github,gitlab,jira,linear,notion,shortcut,trello,none}/   # T4
│   │       └── ai/{claude,codex,gemini,cursor,antigravity}/   # T5, their templates in conf/templates/ (antigravity: Q14)
│   ├── core/                        # the foundations
│   │   ├── call/                    # the decorators that map errors and retry, their policies in conf/app.yaml (D59)
│   │   ├── config/                  # reading, validating and writing harness.yaml (T1)
│   │   ├── credential/              # keyring and environment variables (T8)
│   │   ├── exception/               # the roots of the errors and their exit codes
│   │   ├── file/                    # text files, atomic writes and locks
│   │   ├── git/                     # the Git calls
│   │   ├── http/                    # HttpExchange, the one runnable that sends an HTTP request, on httpx (D59)
│   │   ├── runnable/                # Runnable, AsyncRunnable and the generic RunnableFactory, as the source project's (D36)
│   │   └── terminal/                # the rich kit: theme, prompts, progress, plain and non-interactive output (T9)
│   ├── model/{module,engine,extension,core}/   # the Pydantic models, their enums and exceptions, in the same
│   │                                #   folders as the code that uses them (D37)
│   └── conf/                        # the engine's data, and no code (D56)
│                                    #   app.yaml (one section per catalogue), logger.yaml, templates/<owner>/
├── tests/                           # the same folders as src/hscaffold/, plus convention/, contract/ (every pack and adapter)
│                                    #   e2e/ (init and adopt on temporary folders, on the three systems) and layout/
├── packaging/                       # cx_Freeze set-up, Homebrew formula, winget and Scoop manifests,
│                                    #   install.sh and install.ps1 (T10); demo/, the screencast's sources (REQ-T11-09)
├── docs/                            # manual/, technical/, specs/ (these pages), tickets/<ID>/, benchmark/, demo/; mkdocs.yml at the root (T11)
├── assets/                          # the owner's logo, kept on 2026-12-28 (D23); demo/, the screencast's GIF
└── .github/workflows/               # CI on Windows, macOS and Linux, release pipeline (T10)
```

## <a id="rules-of-the-layout"></a>📏 Rules of the layout

- **One singular word per folder.** Every package folder of `src/hscaffold/` and of `tests/` has a singular, one-word name:
  `model/`, `module/`, `command/`, `adapter/`, `pack/`, `exception/`, `runnable/`, `factory/`, `check/`, `policy/`. A
  word that is uncountable stays as it is (`progress/`, `access/`, `settings/`).
- **A multi-word name is nested.** The first word is the parent folder and the next one the child: `git/host/` and not
  `git_hosts/`, `board/item/` and not `board_items/`, `harness/config/` and not `harness_config/`. A folder named after
  its kind loses the kind, since its parent already says it: the Git adapters are `adapter/git/`, not `adapter/git_adapters/`.
- **Everything about a run is under `run/`.** A run-related folder is a child of a `run/` folder: `model/engine/orchestrator/run/journal/`,
  `model/engine/orchestrator/run/agent/` and `engine/orchestrator/run/agent/`, never `run_journals/` or `agent_runs/`.
- **A folder never repeats its parent's name:** the two merge (`managed/file/`, not `managed/managed_files/`), and a file
  drops the start that repeats a folder it sits in (`machine/reading/reading.py`).
- **One entity, one folder:** the interview models of the catalogue and of a run share `model/module/setup/interview/`, with
  `record/topic/` for the topic of a record and `topic/` for the topic of the catalogue; the setup module groups its
  folders by what they do under `module/setup/{init,check,wizard,generation,interview}/`.
- `command/` holds no logic: each command class calls a module.
- **The code is in layers** ([D54](../06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)), and each one uses only the ones below it: `command/` → `module/` → `engine/` → `extension/` → `core/` → `model/`. No folder is added beside them, and `model/` and `tests/` have the same folders as the code they describe or test. The `layer-imports` test of `tests/convention/` holds both rules.
- `model/` imports only `model/` and `core/exception/`, never logs, and no method of `src/` is a class method ([D37](../06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).
- A pack or an adapter imports the engine's interfaces, never another pack or adapter.
- **The data is in `conf/`** ([D56](../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)): `src/hscaffold/conf/app.yaml` holds every catalogue, one section per catalogue, and `conf/logger.yaml` the logging. No other YAML file and no other Markdown file but `README.md` is in `src/hscaffold/`, kept by the rule `data-placement` of the harness.
- **Templates live in `conf/templates/<owner>/`**, where `<owner>` is the id of the pack or adapter that renders them. Template folders are data, named as the AI tools dictate, and follow the kebab-case rule of D38 rather than the folder rule above. A third-party pack or adapter keeps its templates in a `templates/` folder beside its module, not in `conf/`.
- The repository's own harness, while P0 to P4 build the engine, is a copy of the source project's ([D34](../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)), removed once P5 is done.

## ❓ Open questions

None.

---

⬅️ [T13 AI tool settings and hooks](t13-ai-tool-settings-and-hooks/README.md) · ⬆️ [Up](README.md)
