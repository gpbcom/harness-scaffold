## 🔍 Review T3.01, round 2 (confirm fixes)

**Verdict:** approve

### What changed since round 1
- The modules/rules README now lists the configuration keys in kebab-case, the way `HarnessSection` reads them (D38). It also says that an unknown key is refused.
- The README now says the index refuses a bullet line (`- `) that is not a valid entry. This matches K15's parser decision.
- The README now says an enforcer's path must be an existing *path*, which can be a file or a folder. This matches the `exists()` check.
- The `checks.py` evidence was refreshed, and `verdict.json` now has `passed: true`. Ruff, mypy and pytest pass: 8085 passed, 13 skipped, no warning.

### Acceptance criteria
This round did not change any behaviour, so the criteria and their evidence are as recorded in round 1. The refreshed evidence is in `docs/tickets/T3.01/tests-evidences/` (`verdict.json`, `pytest.txt`, `mypy.txt`, `ruff-check.txt`), and all of it passes.

### Look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/rules/README.md` lines 92-110 and 175-185. This is the only source change in the fix. I checked it against `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/models/config/harness_section.py:33` (`alias_generator`), `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/rules/indexes/index_file.py:46,144` and `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/rules/registries/registry_enforcement.py:105`.

### Assumptions accepted
None new in this round.

### Follow-ups
- README line 93 still names the field `id_prefix`; write it as the key `rules.id-prefix`. Line 95 runs past the README's line width and should be re-wrapped.
