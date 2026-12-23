# 🎫 T3.37: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T3.37`

Round 2 checked only the fixes. Both blocking findings from round 1 are fixed, and the fix diff adds no new blocking defect. The fix diff changes one file, `src/hscaffold/module/spec/README.md`, plus the new `tests-evidences/`.

## 🆕 What changed

- The spec module README now says the change flows are reached through the four sub-commands of `hscaffold spec change` (`new`, `check`, `merge`, `archive`) and links the command layer README. Its Status note lists them too.
- The example proposal in the README now has the shape that `SpecChangeProposalFile` writes and parses: a `### <ID>` heading, one `markdown` fence holding the whole page, and a `sha256:` digest in the base table.

## ☑️ Acceptance criteria

The criteria were judged in round 1. This round re-checks only the evidence.

| Criterion | Evidence | Result |
| --- | --- | --- |
| All criteria of TICKET.md (judged in round 1) | tests-evidences/pytest.txt (22581 passed, 21 skipped), tests-evidences/verdict.json (`passed: true`), ruff-check.txt, ruff-format.txt, mypy.txt, onto-develop.txt | ✅ Pass |

## 🔦 Look at first

- The README example against the parser: `src/hscaffold/module/spec/README.md` ("The change flows") and `src/hscaffold/module/spec/change/proposal/file.py` (`_section_rows`, `_blocks`).
- The command wiring the README now describes: `src/hscaffold/command/spec/change.py` lines 76-81.
- This round touches no identity, permission or data-isolation code.

## 🧐 Assumptions accepted

- No new assumptions this round.

## 🔜 Follow-ups

- The README example puts a three-backtick fence inside another three-backtick fence. This breaks rendering from the end of the example to line 679: the prose and the first Mermaid diagram show as code. Use four backticks for the outer fence.
- Two README lines changed in this round go past 120 columns: the Status note and the E-F4-05 sentence. Rewrap them.
- The README example writes the Modified row as plain text, but `ADDED_RULE` and `MODIFIED_RULE` in `file.py` document `[text](#<anchor>)`. Use one form in both places.
