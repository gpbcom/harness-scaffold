# 🎫 T9.09: Review note

**Verdict:** ✅ Approved (confirm fixes, round 1) · **Branch:** uncommitted on `feature/tickets`

## 🆕 What changed

- `docs/technical/` gains four core pages (architecture with a Mermaid diagram, layout, configuration, coding rules), four interface pages, a pack guide and an adapter guide, all in the mkdocs navigation.
- Each interface page's Signatures block is parsed with `ast` and compared with its abstract class, so changing only one side fails a test.
- Every link, backticked path and dotted `hscaffold.` name on a technical page is checked.
- The guides are run as code: their `<!-- file: -->` blocks are installed as a throw-away distribution, loaded through the `Registry`, and run against the real contract suite.
- Fix in this round: the adapter guide's credentials section now uses the closed `CredentialName` set (`hscaffold credentials set github`, `HSCAFFOLD_GITHUB_TOKEN`). A test ties the guide's example to the enum.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Architecture (Mermaid), layout, harness.yaml configuration, coding rules | `tests/layout/documentation/technical/test_architecture.py`, tests-evidences/pytest.txt | ✅ Pass |
| 2. One page per interface that agrees with its signatures | `test_interface.py::test_the_signatures_match_the_class` | ✅ Pass |
| 3. Named files and classes exist, links resolve | `test_link.py` | ✅ Pass |
| 4. Registration names the entry-point group with a working example | `test_interface.py::test_the_registration_names_its_entry_point_group` | ✅ Pass |
| 5. Pack guide sections | `test_pack.py::test_the_guide_has_its_headings_in_order` | ✅ Pass |
| 6. Adapter guide: interface, scopes, degradations, keyring credentials, contract tests | `test_adapter.py::test_the_credentials_section_names_the_store_and_the_variable` (now checks the names against `CredentialName`), tests-evidences/pytest.txt (22418 passed) | ✅ Pass |
| 7. Sample pack and adapter are found by the registry and pass tests/contract | `test_pack.py`, `test_adapter.py` in-process and child-process runs | ✅ Pass |
| 8. A changed signature fails a test | `test_interface.py::test_a_changed_signature_is_reported` | ✅ Pass |

The checks in tests-evidences/verdict.json (ruff, format, mypy, pytest, ticket refs) passed after the fix.

## 🔦 Look at first

- `docs/technical/guides/adapter.md` section 6, read against `src/hscaffold/model/core/credential/enums.py` and `CredentialToken.variable_of` in `src/hscaffold/model/core/credential/token/token.py`. The guide now matches the code.
- How the guide tests build their samples: `tests/contract/guide/script.py` and `tests/contract/guide/conftest.py`.
- No secrets, permissions or company data are involved: the ticket changes only documentation and tests.

## 🧐 Assumptions accepted

- The ticket's scope covers four interfaces, and its Proposed items are built as proposed.
- K01 to K15, with K13's credentials text corrected: a third-party adapter uses an existing `CredentialName`, and whether it may add its own is an open point.

## 🔜 Follow-ups

- Add the credential-name open point to the assumptions in PROGRESS.md.
- adapter.md line 336 says "Two things" but lists three.
- Earlier follow-ups still stand (in PROGRESS.md): `telemetry` is missing from the module list, relative links into `specs/` break on the published site, tests/layout/README.md has a wording error, and test_pack.py has an unused helper parameter.
