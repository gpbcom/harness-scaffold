## Review of T9.83: round 2 (confirm fixes)

**Verdict:** approve. Both blocking findings from round 1 are fixed, and the fix diff adds no new blocking defect.

### What changed since round 1
- The core instruction README no longer says that an adapter subclasses `EnforcerIndex`. It now says that `InstructionDocument` (module/adoption) builds and uses the index, and that adapters subclass only `InstructionReader` and `SettingReader`.
- The Status note now names all six first-party readers: Claude Code, Codex, Gemini, Cursor, Antigravity CLI and OpenCode.
- The adoption README flowchart now names `enforcement.json`, the file the code actually reads.
- The evidence was refreshed. mypy now passes: the 7 `test_index.py` arg-type errors are gone, and `verdict.json` shows `passed: true`. pytest reports 64627 passed.

### README lines re-read against the code (L-180)
- **Six adapters, each subclassing both readers:** confirmed. `extension/adapter/ai/` holds exactly six tools: antigravity, claude, codex, cursor, gemini and opencode. Each has a `setting.py` that subclasses `SettingReader`, and each reader's `setting_reader()` returns it.
- **The base reader returns no setting reader:** confirmed. `core/instruction/reader.py:322-328` returns `None`.
- **The document builds the index:** confirmed. `module/adoption/instruction/document/document.py:64` builds the index (`self.index = EnforcerIndex()`), and line 146 loops over `self.reader.ENFORCER_INDEX_NAMES`.
- **The file name:** confirmed. `ENFORCER_INDEX_NAMES = ("enforcement.json",)` at `core/instruction/reader.py:76`.
- **The new link:** `../../module/adoption/instruction/document/` points to a folder that exists, and the site-links check finds 0 broken links.

### Acceptance criteria
This round did not change them, and the round-1 results still hold. The latest evidence is `docs/tickets/T9.83/tests-evidences/verdict.json`, where every check passes.

### What to look at first
Nothing new touches identity, permissions or company data isolation. Only two README files and the evidence files changed.

### Assumptions accepted
None new.

### Follow-ups
- `src/hscaffold/core/instruction/README.md`: the EnforcerIndex row names the constant `ENFORCER_INDEX_NAMES` without its owner. Write `InstructionReader.ENFORCER_INDEX_NAMES`.
