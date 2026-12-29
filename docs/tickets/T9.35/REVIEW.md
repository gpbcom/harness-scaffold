# 🎫 T9.35: Review note

**Verdict:** ✅ Approved (confirm fixes, round 1) · **Branch:** `feature/tickets`

## 🆕 What changed

- `hscaffold mcp serve` is a read-only MCP server on stdio. It is an `AsyncRunnable` built by `McpServerFactory`, and its four tools come from the `mcp` catalogue of `app.yaml`.
- The fixes restore `# noqa: E501` and the trailing commas in the split `raise` calls of the MCP models, and remove the trailing whitespace, so `ruff check` and `ruff format --check` pass.
- The READMEs and the manual now describe the code as it is:
  - masking uses only the answer builder's own mask, so a secret registered through the logging kit is not masked yet;
  - arguments are checked against one shared `McpToolArguments` model;
  - every tool advertises `McpAnswer`'s output schema.
- `RecordingGitHost.push_branch` takes `lease`, following `FakeGitHost` on `origin/develop`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The tools listed are the catalogue's four, with their schemas and output model | `test_stdio.py::test_the_tools_listed_are_the_four_of_the_catalogue`, `::test_each_tool_has_a_description_its_schemas_and_its_output_model` | ✅ Pass |
| 2. No file or `.git/hscaffold/` change, and no writing call to the stand-ins | `test_read_only.py` | ✅ Pass |
| 3. No person-only or writing tool in the catalogue | `contract/mcp/catalog/test_catalog.py::test_no_tool_takes_a_writing_or_a_person_only_action` | ✅ Pass |
| 4. An added writing tool fails the contract and is named | `test_catalog.py::test_an_added_writing_tool_fails_the_contract_and_is_named` | ✅ Pass |
| 5. Outside text is marked untrusted, with no token or comment body | `test_untrusted.py` | ✅ Pass. The masking gap is now documented, and the code fix is a follow-up |
| 6. No port, stdio only, logs to stderr, ends when its input closes | `test_stdio.py` | ✅ Pass |
| 7. Without the library: non-zero exit, a named extra, and the doctor reports it | `tests/command/mcp/test_mcp.py`, `tests/module/lifecycle/doctor/mcp/test_lack.py` | ✅ Pass |
| 8. Built as an `AsyncRunnable` by its factory, with tools that hold no logic | `tests/module/mcp/server/test_server.py`, `server/factory/test_factory.py` | ✅ Pass |
| 9. A project that does not use the server sees no change | Only the doctor's info line is added | ✅ Pass |
| 10. Passes on Windows, macOS and Linux | Linux in `tests-evidences/pytest.txt`, and the CI matrix | ⏳ CI |

The last run stopped on an unrelated harness test, `tests/harness/checks/load/test_timeout_room.py` (`TIMEOUT_S` against the longest suite run). It is not this ticket's code, but `checks.py` must pass before the finish.

## 🔦 Look at first

- **Secret masking in served answers:** a served answer uses a new, empty `SecretMask`. Today no answer field carries a token, but the security measure is safer with the logging kit's mask shared. See `src/hscaffold/module/mcp/server/factory/factory.py`, `src/hscaffold/module/mcp/answer/answer.py` and `src/hscaffold/core/credential/store.py`.
- **The rewritten README lines:** `src/hscaffold/module/mcp/README.md` (lines 59-62 and steps 4-6), `src/hscaffold/model/module/mcp/README.md` (the diagram and step 3), and `docs/manual/f03-harness-lifecycle.md:168`.

## 🧐 Assumptions accepted

- **Documenting the masking gap instead of fixing it:** accepted for now. The previous finding allowed this fix, and a code change needs a plan change.
- **Hunks of other work in the shared files** (`app.yaml`, `conf/README.md`, `tests/contract/README.md`): accepted. They come from `origin/develop` moving since the earlier tree.

## 🔜 Follow-ups

- Share the logging kit's `SecretMask` with `McpAnswerBuilder`, test it, and then drop the "not yet masked" caveat.
- Name the doctor's diagnosis among what the tools read. Keep "output model in its metadata" in step 4.
- Rewrap `f03-harness-lifecycle.md:168` to 120 characters.
- The follow-ups carried over from round 1, in `PROGRESS.md`: per-tool input schema validation, the doctor's WARNING level, logging of the `ticket` argument, `link.branch` and `warnings` as outside text, and the REQ-T06-24 mapping.
