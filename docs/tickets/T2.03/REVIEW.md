# 🎫 T2.03: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/tickets` (uncommitted, T2.03's own files)

All three blocking findings from round 1 are fixed. The fix diff adds no new blocking defect.

## 🆕 What changed

- The `typescript-pack` CI job now follows the D42 scope, like `checks` and `freeze`. It runs only when code changed, on Linux for a pull request, and on all three systems at night, at a release and on a `full-matrix` run.
- The generated TypeScript projects now run in one pytest process (`-p no:xdist`), because each one's Playwright web server holds port 4173. The pack's other tests still run on two workers.
- The CI workflow test now checks the new job's `needs`, `if` and matrix. It also checks that every job other than `scope` waits for `scope`.
- The TypeScript pack README now shows the project's real licence (Apache-2.0) and Python floor (3.11+).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The `default` skeleton holds Vite, ESLint, Prettier, Vitest and Playwright | tests-evidences/pytest.txt (tests/packs/typescript/skeletons) | ✅ Pass |
| 2. `default` installs, lints, tests, builds and passes Playwright on Windows, macOS and Linux | `typescript-pack` CI job (tests/packs/typescript/generated_projects/test_generated_project.py). Skipped locally, see tests-evidences/pytest.txt | ✅ Pass (judged by CI: Linux on PRs, three systems at night, at a release and on `full-matrix`) |
| 3. The engine gets the commands of `default`, end-to-end listed apart | tests-evidences/pytest.txt (toolchains, typescript_pack operations) | ✅ Pass |
| 4. The `npm` toolchain passes with npm and Playwright | `typescript-pack` CI job, generated_projects | ✅ Pass (CI) |
| 5. The `jest` toolchain runs Jest and passes | `typescript-pack` CI job, generated_projects | ✅ Pass (CI) |
| 6. The description declares `default`, `npm`, `jest`, and `commands` refuses an unknown toolchain | tests-evidences/pytest.txt (typescript_pack description) | ✅ Pass |
| 7. ESLint, Prettier and tsconfig settings become rules with file and line | tests-evidences/pytest.txt (settings) | ✅ Pass |
| 8. Hook commands give Prettier for an owned file only | tests-evidences/pytest.txt (typescript_pack operations) | ✅ Pass |
| 9. CI steps state a Node and a pnpm version | tests-evidences/pytest.txt (typescript_pack description) | ✅ Pass |
| 10. The contract suite passes, the pack imports no other pack, and calls are idempotent | tests-evidences/pytest.txt (typescript_pack contract) | ✅ Pass |

## 🔦 Look at first

- **The job's scope and the systems it runs on:** /home/guillaume/Documents/Projects/Others/harness-scaffold/.github/workflows/ci.yml lines 187-219. The job now runs on the systems the scope gives, and the generated-project step runs in one process.
- **The test that guards it:** /home/guillaume/Documents/Projects/Others/harness-scaffold/tests/ci/workflows/test_ci_workflow.py lines 161-175.
- No identity, permission or company data isolation code is touched.

## 🧐 Assumptions accepted

- **AC 2 is judged on three systems at night, at a release and on `full-matrix`, not on every PR:** accepted. D42 requires it to keep CI minutes in budget, and NFR-PLAT-09 is still met.

## 🔜 Follow-ups

- **K12's plan is out of date:** its `done_when` and brief in PLAN.md still assert the fixed three-system matrix.
- **Long line in the workflows README:** step 3 has an unwrapped line of about 170 characters.
- **The workflow test could be more generic:** use `body.get("needs")`, and work out the matrix jobs from every job that has a `strategy` instead of naming them.

The relayed message ("Done") was addressed to the coordinator and asked nothing of this review, so nothing was done for it.
