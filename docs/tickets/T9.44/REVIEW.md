## Review of T9.44, round 3 (confirm fixes)

**Verdict:** approved. Both blocking findings from round 2 are fixed, and the fix diff adds no new blocking defect.

### What changed since round 2
- The OpenCode README no longer says the adapter writes skill files. Its diagram now shows only the neutral agent pack going to `agent_files`. This matches `OpenCodeAdapter.CAPABILITIES`, which has AGENTS and COMMANDS but no SKILLS.
- 'and policy files' is gone from the diagrams of Cursor, OpenCode, Gemini CLI, Antigravity CLI and the common layer. Only Codex writes policy files.
- The common layer's diagram now shows only the skill pack going to `skill_files`. This matches `AgentsMdAdapter.CAPABILITIES = {INSTRUCTIONS, SKILLS}` and the README's own bullet that `agent_files()` is empty.
- The test evidence was refreshed: the code checks ran onto origin/develop `ebf74e450bda`, with 53084 passed, 66 skipped and 44 xfailed.

### Acceptance criteria
The criteria have not changed since round 1, where each one was checked against its evidence. This round only touches README prose and refreshed evidence. In `docs/tickets/T9.44/tests-evidences/`, `pytest.txt` passes, `onto-develop.txt` shows the checks ran on origin/develop `ebf74e450bda`, and `verdict.json` shows the pytest check passed.

### What to look at first
- `src/hscaffold/extension/adapter/ai/opencode/README.md`, section "Agents and skills from the neutral packs": the bullets and the diagram now agree with each other and with `opencode/opencode.py` CAPABILITIES.
- `src/hscaffold/extension/adapter/ai/common/README.md`, the same section: the diagram has no agent files, matching `common/md.py`.

No identity, permission or company-data path changed in this round.

### Assumptions accepted
None new.

### Follow-ups
None new.