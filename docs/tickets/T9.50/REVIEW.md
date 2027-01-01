## Review of T9.50, round 2 (confirm fixes)

**Verdict:** approve. All 3 blocking findings from round 1 are fixed, and the fix diff adds no new blocking defect. `verdict.json` records every check as passed, mypy included. The structure check was skipped because other tickets are open.

### What changed in this round
- The four configuration documents (`model/core/config/README.md`, `conf/README.md`, `docs/technical/configuration.md`, `docs/technical/interfaces/language-pack.md`) were rebuilt from `origin/develop`. Against develop they now add only this ticket's text: the `orchestrator.sandbox` key and its refusal, the `sandbox` section of app.yaml and the packs' `package-indexes`, the `package_indexes` operation, `SandboxRequirement`, and `SEOrchestratorConfigInvalidSandbox`.
- The Claude Code adapter README now names the real source of the allowed domains, `request.sandbox.hosts`, and says that `hscaffold doctor` calls `interactive_on`.
- The ticket module README now says what the sandbox code does today. The policy comes from harness.yaml with its company level, plus app.yaml. There is no personal level yet. Only writing Claude Code runs on a machine where the sandbox can run use it.

### Acceptance criteria
No acceptance criterion changed in this round. The round-1 evidence still holds, and `docs/tickets/T9.50/tests-evidences/verdict.json` (passed: true) and `pytest.txt` were recorded again after the fixes.

### What to look at first
- `src/hscaffold/module/ticket/README.md`, 'Sandboxing the agent runs': this is the one sentence where the new wording goes further than the code (follow-up 1).
- `git diff origin/develop -- <each of the four docs>`: almost every line is an added line, as round 1 asked.

### Assumptions accepted
None were reported in this round.

### Follow-ups
1. `module/ticket/README.md`: 'unless the project requires it' suggests that `required` also sandboxes read-only runs and other tools. It only makes a writing Claude Code run be refused where the sandbox cannot run.
2. `conf/README.md`: in the `pack` row, move `package-indexes` after the parenthesis about the manifest and lock files, which belongs to `mergeable-files`.
3. `model/core/config/README.md`: make the wording of the `SEOrchestratorConfigInvalidSandbox` row match its docstring, like the other rows.
