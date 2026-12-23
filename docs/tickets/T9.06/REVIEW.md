## 🔍 Review of T9.06, round 2 (confirm fixes)

**Verdict:** approved. The one blocking finding from round 1 is fixed, and the fix introduces no new blocking defect.

A note on scope: the relayed message "All the plan are approved." was addressed to the coordinator, not to the reviewer. I took no action on it (TKT-19).

### What changed since round 1
- The README now describes the credential scan as the code does it. It names the six kinds in `SecretScan.PATTERNS` (private key, GitHub, GitLab, PyPI, AWS, API) and no longer mentions a password, which the scan never searched for.
- The README now describes provenance the way the workflow builds it. `attest-build-provenance` reads `subject-checksums: release/SHA256SUMS`, so every artefact listed in the file is attested with its own digest. `SHA256SUMS` itself is not a subject.
- The evidence files under `docs/tickets/T9.06/tests-evidences/` were added: mypy, ruff, pytest, plan view, ticket refs, onto-develop and verdict.

### Acceptance criteria
Not reviewed again in this round, as confirm-fixes mode requires. The round-1 results still hold, and the fix changes only README prose, no code.

### What to look at first
- `packaging/README.md` lines 100 to 105 and 231: the reworded bullets and step 4. Compare them with `packaging/checksums/scan.py` (PATTERNS, lines 34 to 41) and `.github/workflows/package-checksums.yml` (lines 70 to 72).

### Assumptions accepted
None new in this round.

### Follow-ups
- The Mermaid node on line 212 still says "attest-build-provenance signs SHA256SUMS". It should say it attests each listed artefact.
- Lines 100 and 231 run past 120 characters. In the bullet, "PyPI ... key" would read better as "token", as step 3 has it.
