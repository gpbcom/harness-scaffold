## 🔍 Review of T0.07, confirm fixes (round 1, continued)

**Verdict:** Approved. Both blocking findings from the previous run are resolved and the fix diff adds no blocking defect.

### What changed since tree 74e9dcd
- The registry README now defines a language pack the way D3 does (Python, TypeScript) and uses a `go` / `GoPack` example. It states NFR-MAINT-02 correctly and points at `tests/registry/test_name_list.py`.
- The parent `src/hscaffold/README.md` has a step 6 for the registry (EntryPointScanner, ContractVerifier, Registry, models/registry/) and no longer lists `registry/` as empty. The owner made this edit through T0.06's diff, since the two tickets land together.
- D38 (merged as #176) is applied. `RegistryKind` values and entry-point groups are now kebab-case (`language-pack`, `hscaffold.language-packs`), matching I-T01-03. The enum, contract and entry tests and both READMEs were updated to match.

### Acceptance criteria
This round does not change them. The round-1 evidence still holds. The checks were re-run on b180c839c620 (origin/develop):
- `tests-evidences/pytest.txt`: 570 passed
- `tests-evidences/mypy.txt`: no issues in 155 files
- `tests-evidences/ruff-check.txt`: clean

### What to look at first
- `src/hscaffold/models/registry/enums.py`: the `group` property builds `hscaffold.` + value + `s`. With kebab values this gives `hscaffold.language-packs`, which matches I-T01-03 line 22. A package that declares a snake_case group would no longer be found. That is what D38 intends.
- `src/hscaffold/README.md` (in T0.06's diff): step 6 and the Status note describe T0.07. They are correct only if T0.06 and T0.07 merge together, as the owner decided.

### Assumptions accepted
- The parent README edit was made through T0.06's owner, with the two tickets finishing back to back into one pull request (TKT-19).
- Kebab-case values and groups follow D38 and I-T01-03.

### Follow-ups
- Add a `registry/` node to the parent README's Mermaid diagram, with a dashed arrow, since no command calls it yet.
- Keep T0.06 and T0.07 landing together, or move the registry lines into T0.07's commit if T0.06 is committed first.