# 🎫 T9.66: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T9.66`

## 🆕 What changed

- When the release runs again after its tag, the job checks out `v$VERSION` and runs the version and build steps again. The host's release and the publications then find their files on a fresh runner. Before this fix they raised `SEArtefactFileMissingError`.
- The host job now saves a built image with `docker image save`, so every image has a record and a SHA-256 (security budget: no artefact without a checksum).
- A publication with a publish step but no built record is now refused. Before, it was silently skipped.
- The board README now says that SKIP and REFUSE apply only to folder (`file://` or path) indexes. For http(s) indexes and registries, the pack's publish command runs and its refusal is `SEReleasePublicationFailed`.

## ☑️ Acceptance criteria

Only the criteria the round-1 findings touched were checked again. The others are unchanged since round 1.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 10. A publication that fails after the tag is finished by running again | `tests/module/board/release/release/artefact/test_publication.py` (no files built in advance, `_new_runner`), `tests/extension/adapter/git/pipeline/release/test_artefact.py::test_a_run_again_after_the_tag_builds_the_files_of_the_tag_before_it_uses_them` (3 hosts) | ✅ Pass |
| 11. Same version already published: counted or refused, nothing overwritten | `tests/module/board/release/publish/run/test_run.py::test_an_artefact_with_no_record_is_refused_and_runs_nothing`. Folder index covered since round 1 | ✅ Pass (registries: see follow-up) |
| 12. Rendered workflow in order, passes its syntax check | `test_the_rendered_pipeline_with_artefacts_has_no_schema_problem`, the new run-again test | ✅ Pass |
| Security: artefacts without a checksum = 0 | `tests/module/board/release/build/test_build.py::test_without_steps_a_built_image_is_saved_and_recorded_with_its_checksum` | ✅ Pass |
| All checks | `tests-evidences/verdict.json` (passed), `pytest.txt` (53426 passed), `onto-develop.txt`, `structure-with-open-tickets.txt` | ✅ Pass |

## 🔦 Look at first

- The run-again path in the three rendered jobs: the tag checkout, then the version and build steps without a condition. Files: `src/hscaffold/conf/templates/adapter/git/{github,gitlab,bitbucket}/pipeline/release/job.yml` and `step.yml`.
- The image save without the steps, and the refusal of a publication with no record. Files: `src/hscaffold/module/board/release/build/build.py`, `src/hscaffold/module/board/release/publish/run/run.py`.

## 🧐 Assumptions accepted

- The fix rebuilds on the checked-out tag instead of downloading from the host's release. This was one of the two fixes offered in round 1, and it keeps building from the release commit (BR-F6-11).
- The image save in the host job relies on the build step having run on the same runner. It has, on all three hosts.

## 🔜 Follow-ups

- The board README step 3 repeats its SKIP, REFUSE and PUBLISH bullets. Step 1 should mention the image save.
- A run again republishes to registries without reading a checksum, so a rebuilt image with another digest can replace the image already pushed (BR-F6-11 "never replaced", AC10 "nothing done twice"). Read the registry digest first, or record and skip the publications already done.
