# 🎫 T2.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A step is `done` only after its files are written, and a kill leaves it `running` (acceptance criteria 1 to 3 of [TICKET.md](TICKET.md)).
- Every refusal names its file and writes nothing (criterion 5 of [TICKET.md](TICKET.md)).
- The models layer imports only `hscaffold.models` and `hscaffold.exceptions` and never logs (D37, [`AGENT.md`](../../../AGENT.md)), and data keys are kebab-case (D38).
- One class per file, one folder per entity, and the sibling-folder rule of [`tests/conventions/helpers.py`](../../../tests/conventions/helpers.py).
- NFR-REL-04: a stop loses at most the step in progress.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When a step is recorded around `perform` | `running` before, `done` or `skipped` after, `failed` only for `SEException` | Catch every exception | A kill leaves `running`, which the resume reruns |
| [📜 D2](#d2) | How the state is built | `model_validate` with kebab-case keys | Keyword construction | More verbose callers and tests |
| [📜 D3](#d3) | Checking `config_hash` | By hand, two `ClassVar`s | Import the `ContentDigest` regex | The format is written twice |
| [📜 D4](#d4) | Errors of the state file | One `SESetupStateFileInvalid` | Re-raise the model's exception | The model's exception class is dropped |
| [📜 D5](#d5) | Removing the state | `unlink` then `rmdir` if empty | `AtomicWrite.remove_leftovers`, `rmtree` | A separate small code path |
| [📜 D6](#d6) | Ended input at the resume question | Resume (UNATTENDED) | Refuse, or let the error propagate | Hides an ended input behind a warning |
| [📜 D7](#d7) | A missing `harness.yaml` | Refused as changed | Treat it as no check | Stops a setup that might be recoverable |
| [📜 D8](#d8) | `step_runners` folder name | Add to `UNRELATED_SIBLINGS` | Rename the folder | One more exemption |
| [📜 D9](#d9) | `with_step` | Rebuild through `model_validate` | `model_copy(update=...)` | A small re-validation cost |
| [📜 D10](#d10) | Resume's enum test location | Moved to `tests/modules/setup/resumes/` | Keep a copy at both paths | Resume tests are split over two folders |
| [📜 D11](#d11) | README diagrams | Flowchart for the resume, class diagram for the state | Sequence diagram, prose only | The flowchart hides which class owns a check |

## <a id="d1"></a>📜 D1: When a step is recorded around `perform`

**Chosen:** save `running` before the runner, `done` or `skipped` after it returns, `failed` on `SEException` only · **Where:** [`src/hscaffold/modules/setup/sequences/sequence.py:91`](../../../src/hscaffold/modules/setup/sequences/sequence.py#L91) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch only `SEException` | A kill (`KeyboardInterrupt`) leaves the step `running`, as UC-F1-09 and the ticket's Ctrl+C assumption require; other exceptions pass untouched | A non-SE bug is not recorded `failed` |
| Catch every exception | Every failure is recorded | A kill would be recorded as a failure, which is not the spec's account |

**Trade-off:** the state shows `running` after a kill or a bug, and both are rerun the same way.

**Revisit when:** the engine needs to tell a bug from a kill in the state.

## <a id="d2"></a>📜 D2: How the state is built

**Chosen:** `model_validate` with kebab-case alias keys, an empty `files` list in step dicts · **Where:** [`src/hscaffold/modules/setup/sequences/sequence.py:144`](../../../src/hscaffold/modules/setup/sequences/sequence.py#L144) · **Source:** K02, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` with aliases | Matches the config (`validate_by_name=False`, `validate_by_alias=True`) and D38 | Less readable |
| Keyword field names | More readable | The model refuses them as extra inputs |
| Wait for the model to accept names | Nicer callers | Outside the tickets' files |

**Trade-off:** test helpers ([`tests/setup/helpers.py`](../../../tests/setup/helpers.py)) are more verbose.

**Revisit when:** the model accepts both names and aliases.

## <a id="d3"></a>📜 D3: Checking `config_hash`

**Chosen:** prefix, length and lowercase-hex alphabet checked by hand · **Where:** [`src/hscaffold/models/setup/states/state.py:52`](../../../src/hscaffold/models/setup/states/state.py#L52) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ By hand with two `ClassVar`s | Respects the `layer-imports` rule | The format is repeated |
| Import the `ContentDigest` regex | One definition | The models layer may not import `hscaffold.managed` |
| A `re` pattern | Short | Not named by the worker beyond the option; the by-hand check also gives field-specific messages |

**Trade-off:** two places state the format.

**Revisit when:** the digest format moves into the models layer.

## <a id="d4"></a>📜 D4: Errors of the state file

**Chosen:** re-raise as `SESetupStateFileInvalid`, cause prefixed by the path, model's action kept · **Where:** [`src/hscaffold/modules/setup/states/state_file.py:102`](../../../src/hscaffold/modules/setup/states/state_file.py#L102) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ One error type | The resume catches one family | Drops the model's exception class |
| Re-raise the model's type with a prefixed cause, as `ManifestFile` does | Consistent with the manifest | Callers catch several types |

**Trade-off:** the original type is only in `__cause__`.

**Revisit when:** a caller needs to tell the model's failures apart.

## <a id="d5"></a>📜 D5: Removing the state

**Chosen:** `unlink(missing_ok=True)` then `rmdir` if empty, in one `OSError` handler · **Where:** [`src/hscaffold/modules/setup/states/state_file.py:225`](../../../src/hscaffold/modules/setup/states/state_file.py#L225) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `unlink` then `rmdir` | Idempotent, never deletes other files of `.hscaffold/` | A separate path from the writer |
| `AtomicWrite.remove_leftovers` | Reuses code | Needs its relative-path API |
| `shutil.rmtree` | Short | Would delete other files of `.hscaffold/` |

**Trade-off:** a few more lines.

**Revisit when:** `AtomicWrite` becomes the shared writer (see the follow-ups).

## <a id="d6"></a>📜 D6: Ended input at the resume question

**Chosen:** `SETerminalNonInteractiveError` becomes UNATTENDED, so it resumes · **Where:** [`src/hscaffold/modules/setup/resumes/resume.py:142`](../../../src/hscaffold/modules/setup/resumes/resume.py#L142) · **Source:** K12, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Resume | A resume only finishes a setup the person already confirmed | Ctrl+D resumes; hidden behind a WARNING log |
| Treat as a refusal | Conservative (UC-F1-09 4a) | Not chosen by the worker |
| Let the error propagate | As `SummaryConfirmation` does | Not chosen by the worker |

**Trade-off:** accepted for the merge only.

**Revisit when:** the follow-up on `confirm()` is taken.

## <a id="d7"></a>📜 D7: A missing `harness.yaml`

**Chosen:** `SESetupResumeConfigChanged` naming the file · **Where:** [`src/hscaffold/modules/setup/resumes/resume.py:102`](../../../src/hscaffold/modules/setup/resumes/resume.py#L102) · **Source:** K12

The conservative refusal (TKT-8): nothing is written, and the file is named. The alternative, resuming without the check, was not weighed by a worker and would break criterion 5. **Revisit when:** a spec says what a missing configuration means.

## <a id="d8"></a>📜 D8: The `step_runners` folder name

**Chosen:** add to `UNRELATED_SIBLINGS` · **Where:** [`tests/conventions/helpers.py:30`](../../../tests/conventions/helpers.py#L30) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Exemption | Keeps the pinned interface name | One more exemption, and its reason names the wrong sibling (follow-up) |
| Rename | No exemption | The interface fixes the name |

**Revisit when:** the interface is renamed.

## <a id="d9"></a>📜 D9: `with_step`

**Chosen:** rebuild through `model_validate` · **Where:** [`src/hscaffold/models/setup/states/state.py:161`](../../../src/hscaffold/models/setup/states/state.py#L161) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | Keeps the unique id and order guarantees | A small cost per call |
| `model_copy(update=...)` | Cheaper | Skips validation |

**Revisit when:** profiling shows the cost.

## <a id="d10"></a>📜 D10: Resume's enum test location

**Chosen:** moved to [`tests/modules/setup/resumes/test_enums.py`](../../../tests/modules/setup/resumes/test_enums.py), not copied · **Source:** K06

A move leaves one test class and no duplicate to keep in step; a copy would run the same tests twice. The cost is that the resume's tests are in two folders (follow-up). **Revisit when:** the enum-tests scanner learns the `tests/setup` mirror.

## <a id="d11"></a>📜 D11: README diagrams

**Chosen:** a Mermaid flowchart of the resume in [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md), and a class diagram plus a worked `setup.json` in [`src/hscaffold/models/setup/README.md`](../../../src/hscaffold/models/setup/README.md) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and class diagram | Shows the refusals of UC-F1-09 at a glance; fields, enums and methods together | Hides which class owns a check, given by the list below it |
| Sequence diagram | Shows the classes | Not chosen by the worker |
| Prose only, enum table | Short | No overview |

**Revisit when:** the resume is wired by T2.13.

## 🧐 Assumptions behind the choices

- Construction by alias only and `files` required: supports [D2](#d2).
- The `config_hash` format repeated because the models layer may not import `hscaffold.managed`: supports [D3](#d3).
- Model errors re-raised as one type: supports [D4](#d4).
- A kill leaves `running` (UC-F1-09): supports [D1](#d1).
- End of input resumes, accepted for the merge only: supports [D6](#d6).
- A missing `harness.yaml` counts as changed: supports [D7](#d7).
- The `step_runners` reason wording is a follow-up: supports [D8](#d8).
- The enum test was moved: supports [D10](#d10).
