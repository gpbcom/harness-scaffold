# 🎫 T1.08: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T1.08`

## 🆕 What changed

- This round only checks the one blocking finding left from rounds 1 to 3: the ai/ README still calls `gemini/` a placeholder.
- The owner settled it by changing the scope. The Gemini wording of `src/hscaffold/adapters/ai/README.md` moved to T1.11 (T1.11 TICKET.md, scope line and AC7, 2026-12-06), and T1.08's plan was changed to match: K10 writes only `gemini/README.md` and must not touch `ai/README.md`.
- Since tree 02b2c85 the diff touches only `docs/tickets/T1.08/` (PLAN.md, PROGRESS.md, REVIEW.md and the evidence files). No source or test file changed, so no new defect can come from it.

## ☑️ Acceptance criteria

No code or test changed since round 3. The earlier evidence still holds, and it was run again:

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Project scope writes GEMINI.md and .gemini/ and lists them in the manifest | `tests/adapters/ai/gemini/templates/test_template_generation.py`, `tests-evidences/pytest.txt` | ✅ Pass. Shown by a simulated generation, not by the `hscaffold upgrade` command (see follow-ups). |
| 2. Global scope writes under ~/.gemini/, and nothing that belongs to one repository goes there | `test_template_generation.py`, `test_gemini_adapter_files.py` | ✅ Pass. Same limit as criterion 1. |
| 3. When a skill exists at both scopes, the project one wins | `test_gemini_adapter_scopes.py` | ✅ Pass |
| 4. Headless run uses `gemini -p` with the model of the tier, the tool limits and the output that is read back | `test_gemini_adapter_headless.py`, `tests/adapters/ai/gemini/outputs/test_output_reader.py` | ✅ Pass |
| 5. Each thing Gemini CLI lacks is listed with what replaces it and a message | `test_gemini_adapter_lacks.py` | ✅ Pass |
| 6. The adapter passes the adapter-interface contract tests | `test_gemini_adapter_contract.py` | ✅ Pass |
| 7. A scope the adapter does not declare is refused, and the error names it | `test_gemini_adapter_scopes.py` | ✅ Pass |

`tests-evidences/pytest.txt`: 3187 passed, 10 skipped. `ruff-check.txt` and `mypy.txt` are clean.

## 🔦 Look at first

- How the owner moved the scope: `docs/tickets/T1.11/TICKET.md` (scope line and AC7) and `docs/tickets/T1.08/PLAN.md` (the K10 brief). Check that T1.11's plan really gives `src/hscaffold/adapters/ai/README.md` to a task. Its PLAN.md line 62 still calls that README a container that no task owns.
- No identity, permission or company-data code is touched. This ticket is an adapter of the engine and has no screen.

## 🧐 Assumptions accepted

- `src/hscaffold/adapters/ai/README.md` belongs to T1.12, and T1.11 names Gemini in it. Accepted: the owner recorded this scope decision, and it keeps the parallel tickets off each other's files (TKT-16).

## 🔜 Follow-ups

- New, for T1.11: give `ai/README.md` to a task in T1.11's plan so that AC7 is met. That task should replace the "placeholder" wording at lines 22 and 136, add GeminiAdapter to the class diagram, add `gemini/` to the step 3 list and the Structure tree, and link `gemini/README.md`.
- Carried over and already listed in PROGRESS.md: one way to resolve templates across adapters, so that `hscaffold upgrade` itself proves AC1 and AC2; kebab-case FORBIDDEN_ACTIONS names that match across adapters; sending the prompt on stdin to stay under the Windows command-line limit; SCOPE_PRECEDENCE, which no code reads; citing REQ-T08-04 in the Gemini README; and the 36 unrelated graphify files given to K10.
