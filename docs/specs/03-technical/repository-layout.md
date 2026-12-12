🏠 [Harness-Scaffold specifications](../README.md) › ⚙️ [Technical capabilities](README.md) › 🗂️ Repository layout

# 🗂️ Repository layout

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Summary

The layout of the `harness-scaffold` repository (Proposed). One installable package, `hscaffold`, holds the engine,
the first-party language packs and the adapters; first-party packs and adapters register through the same entry
points a third-party package uses ([REQ-T01-05](t01-engine-core/README.md)), so the plugin interface is proven on them.
The code follows SimpleERP's `AGENT.md` ([D21](../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)):
one class per file, at most five Python files per folder, sub-folders by entity.

## Tree

```text
harness-scaffold/
├── pyproject.toml, uv.lock          # the uv project, the entry points of the first-party packs and adapters
├── src/hscaffold/
│   ├── command/                     # one Typer command class per command: init, adopt, upgrade, doctor, uninstall,
│   │                                #   spec, rule, ticket, board, release, qa, hook (T1)
│   ├── model/                       # the Pydantic models by domain and entity, their enums and exceptions (D37)
│   ├── config/                      # reading, validating and writing harness.yaml (T1)
│   ├── registry/                    # discovery of packs and adapters through entry points (T1)
│   ├── runnable/                    # Runnable, AsyncRunnable and the generic RunnableFactory, as SimpleERP's (D36)
│   ├── terminal/                    # the rich kit: theme, prompts, progress, plain and non-interactive output (T9)
│   ├── managed/                     # templates, rendering, manifest, overrides, drift (T7)
│   ├── credential/                  # keyring and environment variables (T8)
│   ├── orchestrator/                # task graph, agent runs (run/), worktrees, hand-offs, journal, progress (T6)
│   ├── module/
│   │   ├── setup/                   # init: wizard, summary, generation, replay, resume, interview (F1)
│   │   ├── adoption/                # adopt: scan, extraction, inference, review (F2)
│   │   ├── lifecycle/               # upgrade, scopes, doctor, uninstall (F3)
│   │   ├── spec/                    # specifications and retro-specs (F4)
│   │   ├── ticket/                  # tickets: open, plan, run, verify, review, finish (F5)
│   │   ├── board/                   # board, GitFlow and release (F6)
│   │   ├── rule/                    # rules, enforcement, hooks, efficiency (F7)
│   │   └── qa/                      # QA persona fleet (F8)
│   ├── pack/
│   │   ├── python/                  # the Python pack, its templates/ and its convention checks (T2)
│   │   └── typescript/              # the TypeScript pack (T2)
│   └── adapter/
│       ├── git/{github,gitlab,bitbucket,plain}/          # T3
│       ├── pm/{github,jira,gitlab,none}/                  # T4 (github/project/ for GitHub Projects)
│       └── ai/{claude,codex,gemini,cursor,antigravity}/   # T5, each with its templates/ (antigravity: Q14)
├── tests/                           # mirrors src/hscaffold/, plus convention/, contract/ (every pack and adapter)
│                                    #   e2e/ (init and adopt on temporary folders, on the three systems) and layout/
├── packaging/                       # cx_Freeze set-up, Homebrew formula, winget and Scoop manifests,
│                                    #   install.sh and install.ps1 (T10)
├── docs/                            # manual/, technical/, specs/ (these pages), tickets/<ID>/; mkdocs.yml at the root (T11)
├── assets/                          # the logo the owner provides, a placeholder until then (D23)
└── .github/workflows/               # CI on Windows, macOS and Linux, release pipeline (T10)
```

## Rules of the layout

- **One singular word per folder.** Every package folder of `src/hscaffold/` and of `tests/` has a singular, one-word name:
  `model/`, `module/`, `command/`, `adapter/`, `pack/`, `exception/`, `runnable/`, `factory/`, `check/`, `policy/`. A
  word that is uncountable stays as it is (`progress/`, `access/`, `settings/`).
- **A multi-word name is nested.** The first word is the parent folder and the next one the child: `git/host/` and not
  `git_hosts/`, `board/item/` and not `board_items/`, `harness/config/` and not `harness_config/`. A folder named after
  its kind loses the kind, since its parent already says it: the Git adapters are `adapter/git/`, not `adapter/git_adapters/`.
- **Everything about a run is under `run/`.** A run-related folder is a child of a `run/` folder: `model/run/journal/`,
  `model/run/agent/` and `orchestrator/run/agent/`, never `run_journals/` or `agent_runs/`.
- **A folder never repeats its parent's name:** the two merge (`managed/file/`, not `managed/managed_files/`), and a file
  drops the start that repeats a folder it sits in (`machine/reading/reading.py`).
- **One entity, one folder:** the interview models of the catalogue and of a run share `model/interview/`, with
  `record/topic/` for the topic of a record and `topic/` for the topic of the catalogue; the setup module groups its
  folders by what they do under `module/setup/{flow,screen,check,wizard,summary,generation,interview}/`.
- `command/` holds no logic: each command class calls a module (Proposed).
- The layers are `command/` → the domains and modules → `model/`: `model/` imports only `model/` and `exception/`, never logs, and no method of `src/` is a class method ([D37](../06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).
- A pack or an adapter imports the engine's interfaces, never another pack or adapter (Proposed).
- Templates live beside the pack or adapter that renders them, in its `templates/` folder (Proposed): template folders are data, named as the AI tools dictate, and follow the kebab-case rule of D38 rather than the folder rule above.
- The repository's own harness, while P0 to P4 build the engine, is a copy of SimpleERP's ([D34](../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)), removed once P5 is done.

## Open questions

None.

---

⬅️ [T13 AI tool settings and hooks](t13-ai-tool-settings-and-hooks/README.md) · ⬆️ [Up](README.md)
