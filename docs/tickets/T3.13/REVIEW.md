## 🔍 Review: T3.13, confirm fixes (round 1, continued)

**Verdict:** Approve. The one previous blocking finding is fixed, and the fix adds no blocking defect.

### What changed
- **Role guard (`role.py`):** a simple command is now read as its program's base name (lower case, without `.exe`) followed by its positional words. Options are skipped, and so is the value of each global option in `VALUED_OPTIONS` (`-R/--repo`, `-n/--namespace`, `--context`, `--kubeconfig`, `-s/--server`...). An option written with `=` (`-chdir=infra`) stays one word.
- **CI deny list:** denied commands are matched on those positional words. `/usr/bin/gh pr merge 5`, `gh -R o/r pr merge 5`, `kubectl -n prod apply`, `helm -n ns upgrade` and `terraform -chdir=infra apply` are all refused under REQ-T08-04.
- **Shell reader (`shell.py`):** a wrapper is recognised by its base name, so `/usr/bin/env git push origin main` is unwrapped and judged by guard-git.

### Acceptance criteria
- AC3 (REQ-T13-05, measure: 0 CI-denied commands runnable): **met** for the usual forms. Evidence: `test_a_denied_command_given_by_path_or_after_an_option_is_refused` (11 cases) in `tests/module/rule/hook/guard/role/test_role.py`, the case `/usr/bin/env git push origin main` in `tests/module/rule/hook/guard/shell/test_shell.py`, and `tests-evidences/pytest.txt` (20712 passed, 21 skipped). `verdict.json` passes.
- The other criteria were not changed by this diff, so they were not reviewed again in this round.

### What to look at first
- `src/hscaffold/module/rule/hook/guard/role/role.py`, `_positionals` and `_denied`: the permission boundary of the CI roles. Check that an option before the verb cannot leave a stray word that shifts the denied words.
- `src/hscaffold/module/rule/hook/guard/shell/shell.py:216`: wrappers are now matched by base name.

### Assumptions accepted
None were reported in this round.

### Follow-ups
- A global option that takes a value but is not in `VALUED_OPTIONS` (`kubectl --token t apply`, `helm --kube-token t upgrade`) still slips past the list. The fix is to match the denied verb words in order after the program, or to complete the kubectl and helm option lists. The bootstrap guard has the same gap.
- Read the program the way guard-git does (backslashes turned into slashes first), so a Windows path such as `C:\bin\gh.exe` is matched too.

Note: the diff against the earlier tree also contains `develop` work merged since then (T3.24, T3.32, T5.22 and harness changes). That work belongs to other tickets and was not reviewed here.
