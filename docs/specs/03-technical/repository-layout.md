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
│   ├── commands/                    # one Typer command class per command: init, adopt, upgrade, doctor, uninstall,
│   │                                #   spec, rule, ticket, board, release, qa, hook (T1)
│   ├── models/                      # the Pydantic models by domain and entity, their enums and exceptions (D37)
│   ├── config/                      # reading, validating and writing harness.yaml (T1)
│   ├── registry/                    # discovery of packs and adapters through entry points (T1)
│   ├── runnables/                   # Runnable, AsyncRunnable and the generic RunnableFactory, as SimpleERP's (D36)
│   ├── terminal/                    # the rich kit: theme, prompts, progress, plain and non-interactive output (T9)
│   ├── managed/                     # templates, rendering, manifest, overrides, drift (T7)
│   ├── credentials/                 # keyring and environment variables (T8)
│   ├── orchestrator/                # task graph, agent runs, worktrees, hand-offs, journal, progress (T6)
│   ├── modules/
│   │   ├── setup/                   # init: wizard, summary, generation, replay, resume (F1)
│   │   ├── adoption/                # adopt: scan, extraction, inference, review (F2)
│   │   ├── lifecycle/               # upgrade, scopes, doctor, uninstall (F3)
│   │   ├── specs/                   # specifications and retro-specs (F4)
│   │   ├── tickets/                 # tickets: open, plan, run, verify, review, finish (F5)
│   │   ├── board/                   # board, GitFlow and release (F6)
│   │   ├── rules/                   # rules, enforcement, hooks, efficiency (F7)
│   │   └── qa/                      # QA persona fleet (F8)
│   ├── packs/
│   │   ├── python/                  # the Python pack, its templates/ and its convention checks (T2)
│   │   └── typescript/              # the TypeScript pack (T2)
│   └── adapters/
│       ├── git/{github,gitlab,bitbucket,plain}/          # T3
│       ├── pm/{github_projects,jira,gitlab}/              # T4
│       └── ai/{claude_code,codex,gemini,cursor,antigravity}/  # T5, each with its templates/ (antigravity: Q14)
├── tests/                           # mirrors src/hscaffold/, plus conventions/, contracts/ (every pack and adapter)
│                                    #   e2e/ (init and adopt on temporary folders, on the three systems) and layout/
├── packaging/                       # cx_Freeze set-up, Homebrew formula, winget and Scoop manifests,
│                                    #   install.sh and install.ps1 (T10)
├── docs/                            # manual/, technical/, specs/ (these pages), tickets/<ID>/; mkdocs.yml at the root (T11)
├── assets/                          # the logo the owner provides, a placeholder until then (D23)
└── .github/workflows/               # CI on Windows, macOS and Linux, release pipeline (T10)
```

## Rules of the layout

- `commands/` holds no logic: each command class calls a module (Proposed).
- The layers are `commands/` → the domains and modules → `models/`: `models/` imports only `models/` and `exceptions/`, never logs, and no method of `src/` is a class method ([D37](../06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).
- A pack or an adapter imports the engine's interfaces, never another pack or adapter (Proposed).
- Templates live beside the pack or adapter that renders them, in its `templates/` folder (Proposed).
- The repository's own harness, while P0 to P4 build the engine, is a copy of SimpleERP's ([D34](../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)), removed once P5 is done.

## Open questions

None.

---

⬅️ [T13 AI tool settings and hooks](t13-ai-tool-settings-and-hooks/README.md) · ⬆️ [Up](README.md)
