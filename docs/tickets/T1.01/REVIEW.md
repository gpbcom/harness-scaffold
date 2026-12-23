# 🎫 T1.01: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T1.01`

Round 2 confirmed the fixes for the two blocking README findings from round 1 (TKT-29). Both are resolved, and the fix diff adds no new blocking defect.

## 🆕 What changed

- The engine can now fill a template from the validated `harness.yaml`. `TemplateRenderer` finds the template by its id, fills in every placeholder, returns the text with the template's id and version (`RenderedFile`), and can write the file.
- `TextFile` is now the only code that reads and writes text. It uses UTF-8 with `\n` line endings and no byte order mark.
- Errors belong to two families based on `SEError`: `SETemplateError` (template not found, variable missing, variable invalid) and `SETextFileError` (file unreadable, file unwritable).
- The models `Template` and `RenderedFile` are new, in `models/managed/`.
- The fix round only updated three READMEs: `src/hscaffold/`, `models/` and `models/managed/`. They now describe the renderer that exists.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Same bytes on Windows, macOS and Linux | tests-evidences/pytest.txt (1533 passed, 10 skipped) | ✅ Pass |
| 2. A missing variable stops rendering; the error names the variable and the template; no file is written | tests-evidences/pytest.txt | ✅ Pass |
| 3. The id and version are returned with the text | tests-evidences/pytest.txt | ✅ Pass |
| 4. Rendering the same input twice gives identical output | tests-evidences/pytest.txt | ✅ Pass |
| 5. Files are written with `\n` line endings, as UTF-8, with no byte order mark | tests-evidences/pytest.txt | ✅ Pass |
| 6. Text that is not valid UTF-8 gives an error that names the file | tests-evidences/pytest.txt | ✅ Pass |
| 7. An unknown template id gives an error that names it; nothing is written | tests-evidences/pytest.txt | ✅ Pass |

Code checks: tests-evidences/ruff-check.txt, ruff-format.txt, mypy.txt and onto-develop.txt (run on origin/develop 9a47f9649e21).

## 🔦 Look at first

- **How a placeholder is looked up and turned into text** (`_lookup`, `_text_of`), and how a refused variable is reported: `src/hscaffold/managed/templates/template_renderer.py`.
- **Nothing is written when rendering fails:** `write` calls `render` first. Same file.
- **Reading and writing bytes** (normalising line endings, the byte order mark, logging only the error's type): `src/hscaffold/managed/texts/text_file.py`.
- This ticket touches no identity, permissions or company data.

## 🧐 Assumptions accepted

- The criteria cite REQ-T07-01, REQ-T07-05 and I-T07-01 because the roadmap row names no use case: accepted.
- The rule that a template reads only the configuration, the Proposed names, and the handling of templates that are not text are all left out: accepted, since these points are still Proposed (TKT-8).
- No template engine library is picked: accepted, since the specifications name none.
- Running the three-system CI matrix belongs to P0: accepted.

## 🔜 Follow-ups

- `src/hscaffold/models/README.md`: add the missing comma after `(`models/config/`)` in the Overview.
- `src/hscaffold/models/managed/README.md`: rewrap the Status note to the width of the lines around it.
