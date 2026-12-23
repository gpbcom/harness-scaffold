# T6.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🎯 Constraints

- A long-lived, shared or non-GitFlow branch is refused before any push, and release and hotfix branches go to the main branch ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), acceptance criteria 2, 4 and 5 of [TICKET.md](TICKET.md)).
- One pull request per branch, and a failure after the push leaves the branch pushed and says so (acceptance criteria 3, 9 and 10, [UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
- No agent merges ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)); no secret is printed or logged ([security](../../specs/05-non-functional/security.md)); no degradation is silent ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md)).
- A command class holds no logic, at most five Python files per folder, one class per file ([AGENT.md](../../../AGENT.md)).

## ⚖️ Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [D1](#d1) | Shape of the flow | A flow class and a rule class | One class | One more file and folder |
| [D2](#d2) | Error family | Seven errors with exit codes | One error | More classes |
| [D3](#d3) | Branch prefixes | A `ClassVar` default | A `git.branch-prefixes` key | Not configurable |
| [D4](#d4) | Base of a release branch | Main branch | Development branch | Taken from the rule, not the use case |
| [D5](#d5) | Caller of the adapter | Agent | Person | No reserved operation is possible |
| [D6](#d6) | When the label is ensured | After find or open | Before opening | Differs from the use case order |
| [D7](#d7) | Label and automerge failures | Degradation warns, refusal raises | Raise on both | A warning can be missed |
| [D8](#d8) | Credential handling | One `try` for the steps after the push | One per helper | The message cannot name the step |
| [D9](#d9) | Find and open | One helper, one `except` | Two helpers | The cause does not say which failed |
| [D10](#d10) | Automerge refusal error | One builder, log at each raise | Log in the builder | A log line written twice |
| [D11](#d11) | "Will not merge" warning | Inside the automerge helper | A branch in `publish` | One helper does two things |
| [D12](#d12) | Branch refusal | One chain, one log and raise | One per branch | An `Optional` local |
| [D13](#d13) | Reading the branch | `git symbolic-ref` | `rev-parse` or `--show-current` | A Git failure reads as no branch |
| [D14](#d14) | Title, body and their order | Branch name, empty body, read first | Require both | Plain default text |
| [D15](#d15) | Ticket finish | Not wired | Reuse the finish code | Two publication paths remain |
| [D16](#d16) | Hooks | Rely on the existing guard | Add a hook | Windows stays open |
| [D17](#d17) | K06 patch | Reuse the first attempt's patch | Rewrite | None beyond the check |
| [D18](#d18) | Stand-in host | One class for three hosts | Three classes or HTTP | Adapter HTTP not exercised |
| [D19](#d19) | Recording calls | Override public operations | Record in private hooks | Verbose |
| [D20](#d20) | Push in tests | Real push to a bare remote | Record only | Slower |
| [D21](#d21) | Where the flow is imported | In test files | A fixture in conftest | A helper per class |
| [D22](#d22) | Error test table | One table with the base | A list per case | A trivial case |
| [D23](#d23) | Export test | One equality | Two tests | Less precise name on failure |
| [D24](#d24) | Renamed-branch test names | Names with GitFlow prefixes | Plain names | Unusual names |
| [D25](#d25) | No-repository test | `GIT_CEILING_DIRECTORIES` | Trust `tmp_path` | One more line |
| [D26](#d26) | Git helpers in the rule test | Methods of the class | `helpers.py` and conftest | Not shared |
| [D27](#d27) | Building `GitConfig` in a test | `model_validate` with kebab keys | Keyword arguments | A string for the host |
| [D28](#d28) | Command refusal assertion | Exception type too | Exit code only | Depends on another task |
| [D29](#d29) | Refused branches in command test | One parametrised test | Two tests | Criteria only in case ids |
| [D30](#d30) | Plain Git command test | Compares commits too | Branch name only | A little more than asked |
| [D31](#d31) | README flow | Flowchart and ten steps | Sequence diagram or prose | A longer page |
| [D32](#d32) | README class diagram | In the board diagram | Its own README | A longer diagram |
| [D33](#d33) | README credential sentence | Match the code | Change the code | Push refusal stays as it is |
| [D34](#d34) | Command README note | A sentence in the board paragraph | A separate section | A dense paragraph |
| [D35](#d35) | Command README lists | Table, tree and diagram updated | Leave the diagram | Hand-written edge |
| [D36](#d36) | Command README exit codes | Not listed | List them | Reader follows the module |

## <a id="d1"></a>D1: Shape of the flow

**Chosen:** `BranchPublication(BoardFlow)` with `PublicationBranch` for the GitFlow rule · **Where:** [`src/hscaffold/module/board/publication/publication.py:39`](../../../src/hscaffold/module/board/publication/publication.py#L39), [`src/hscaffold/module/board/publication/branch/branch.py:15`](../../../src/hscaffold/module/board/publication/branch/branch.py#L15) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Flow and rule classes | The rule is tested without a host; the flow reuses the configuration loading of [`src/hscaffold/module/board/flow.py:53`](../../../src/hscaffold/module/board/flow.py#L53) | One more folder |
| One class | Fewer files | Branch rules and host calls mixed in one long class |

**Trade-off:** an extra entity folder for a rule that is easy to test alone.

**Revisit when:** another command needs the same GitFlow rule outside the board module.

## <a id="d2"></a>D2: The error family

**Chosen:** `SEPublicationError` and six subclasses, usage exit code for the branch and body errors, failure for the rest · **Where:** [`src/hscaffold/module/board/publication/exception/publication_errors.py:11-78`](../../../src/hscaffold/module/board/publication/exception/publication_errors.py#L11-L78) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One error per failure | Matches the error flows of the use case and the naming of [AGENT.md](../../../AGENT.md); tests assert each | Seven classes |
| One error with a message | Shorter | A caller and a test cannot tell the failures apart |

**Trade-off:** the use case says only "non-zero", so the split between the two codes is the plan's own.

**Revisit when:** the specification states exit codes.

## <a id="d3"></a>D3: Where the branch prefixes live

**Chosen:** `PREFIXES` as a `ClassVar` · **Where:** [`src/hscaffold/module/board/publication/branch/branch.py:28-30`](../../../src/hscaffold/module/board/publication/branch/branch.py#L28-L30) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` default | Stays inside the ticket's areas | A project cannot change the prefixes |
| `git.branch-prefixes` key | [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) lists it (Proposed) | Changes [`src/hscaffold/model/core/config/git/config.py`](../../../src/hscaffold/model/core/config/git/config.py), outside the areas |

The shared branch `feature/tickets` is a `ClassVar` for the same reason: no key is stated for it.

**Trade-off:** a Proposed setting is left out.

**Revisit when:** the owner confirms the key.

## <a id="d4"></a>D4: The base of a release branch

**Chosen:** the main branch · **Where:** [`src/hscaffold/module/board/publication/branch/branch.py:80-91`](../../../src/hscaffold/module/board/publication/branch/branch.py#L80-L91) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Main | BR-F6-01 says only `release/` and `hotfix/` go to main | UC-F6-04 gives no base for a release |
| Development | Treats it like other work | Contradicts BR-F6-01 |

**Trade-off:** an assumption taken from the business rule.

**Revisit when:** UC-F6-04 states a release base.

## <a id="d5"></a>D5: Who the adapter is built for

**Chosen:** `GitCaller.AGENT` · **Where:** [`src/hscaffold/module/board/publication/publication.py:328`](../../../src/hscaffold/module/board/publication/publication.py#L328) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Agent | Least privilege; a merge would be refused (REQ-T08-04) | A person gets the same limits |
| Person | A developer types the command | Allows reserved operations the flow never needs |

**Trade-off:** none in behaviour, since the flow calls no reserved operation.

**Revisit when:** the publication needs an operation reserved to a person.

## <a id="d6"></a>D6: When the label is ensured

**Chosen:** after the pull request is found or opened · **Where:** [`src/hscaffold/module/board/publication/publication.py:260-268`](../../../src/hscaffold/module/board/publication/publication.py#L260-L268) · **Source:** plan, raised by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ After | New and existing pull requests take one path (alternative flow A1) | Differs from step 6 of UC-F6-04 |
| Before opening | Follows the use case | A second path for an existing pull request |

**Trade-off:** the order differs, the result does not.

**Revisit when:** a host needs the label to exist at opening.

## <a id="d7"></a>D7: Label and automerge failures

**Chosen:** a degradation (and a refused `ensure_label`) warns and goes on; a refused label or automerge raises · **Where:** [`src/hscaffold/module/board/publication/publication.py:262-273`](../../../src/hscaffold/module/board/publication/publication.py#L262-L273) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn on degradation, raise on refusal | A host that lacks a feature still succeeds; error flow 7a fails loudly | The exit code is zero with a pull request that may wait |
| Raise on both | Nothing is missed | The GitHub CI-files path and Bitbucket would always fail |

`enable_automerge` is called whenever the host has the capability, so GitLab and Bitbucket turn their own mechanism on ([`src/hscaffold/module/board/publication/publication.py:287-289`](../../../src/hscaffold/module/board/publication/publication.py#L287-L289)).

**Trade-off:** one case prints no "will not merge" line (see the follow-ups).

**Revisit when:** that follow-up is taken.

## <a id="d8"></a>D8: Where credential errors are caught

**Chosen:** one `try` in `publish` · **Where:** [`src/hscaffold/module/board/publication/publication.py:337-348`](../../../src/hscaffold/module/board/publication/publication.py#L337-L348) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One `try` | One place and one message | The message cannot say which step failed |
| One per helper | Names the step | Three copies |

**Trade-off:** the wording is wrong for the label and automerge steps (follow-up). The push is outside the handler.

**Revisit when:** that follow-up is taken.

## <a id="d9"></a>D9: Find and open

**Chosen:** one helper, one `except` · **Where:** [`src/hscaffold/module/board/publication/publication.py:207-244`](../../../src/hscaffold/module/board/publication/publication.py#L207-L244) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | Less repetition | Only the host's cause says which call failed |
| Two helpers | Each error names its call | Repeated handling |

**Trade-off:** a degraded find counts as no open pull request, and an open is tried.

**Revisit when:** the two need different handling.

## <a id="d10"></a>D10: Building the automerge refusal

**Chosen:** a sync helper builds the error, each raise site logs · **Where:** [`src/hscaffold/module/board/publication/publication.py:161-175`](../../../src/hscaffold/module/board/publication/publication.py#L161-L175) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Builder, log at each raise | One message; the `raise-log` convention passes | Log line written twice |
| Log inside the builder | No repeat | The `raise-log` scanner rejects it |
| Write the exception out twice | No helper | The message is duplicated |

**Trade-off:** a repeated log line.

**Revisit when:** the scanner accepts a logging helper.

## <a id="d11"></a>D11: The "will not merge by itself" warning

**Chosen:** in the automerge helper · **Where:** [`src/hscaffold/module/board/publication/publication.py:297-299`](../../../src/hscaffold/module/board/publication/publication.py#L297-L299) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ In the helper | `publish` stays short | The helper does two related things |
| A branch in `publish` | One purpose per method | Longer `publish` |

**Trade-off:** two duties in one helper.

**Revisit when:** the warning covers degraded labels too.

## <a id="d12"></a>D12: Shape of the branch refusal

**Chosen:** one `if`/`elif` chain, then one log and raise · **Where:** [`src/hscaffold/module/board/publication/branch/branch.py:62-78`](../../../src/hscaffold/module/board/publication/branch/branch.py#L62-L78) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One raise | One `ERROR` log and one message shape | An `Optional` local |
| A raise per branch | No local | Four copies |
| A private helper | Hides the shape | One more method |

**Trade-off:** the long-lived test comes first, so a renamed long-lived branch with a GitFlow prefix is still refused.

**Revisit when:** a reason needs a different action.

## <a id="d13"></a>D13: Reading the checked-out branch

**Chosen:** `git symbolic-ref --quiet --short HEAD`, Git errors become a refusal · **Where:** [`src/hscaffold/module/board/publication/branch/branch.py:102-109`](../../../src/hscaffold/module/board/publication/branch/branch.py#L102-L109) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `symbolic-ref` | A detached HEAD and no repository both fail, one `except` | A missing or slow Git also reads as "no branch", the cause only in the chain |
| `git rev-parse --abbrev-ref HEAD` | Common | Answers `HEAD` when detached |
| `git branch --show-current` | Short | Answers an empty string when detached |

**Trade-off:** a less precise message for a broken Git.

**Revisit when:** users meet that confusion.

## <a id="d14"></a>D14: Title and body

**Chosen:** branch name as title, empty body, the file read before any Git or host call · **Where:** [`src/hscaffold/module/board/publication/publication.py:322-327`](../../../src/hscaffold/module/board/publication/publication.py#L322-L327) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Defaults, read first | The command runs without options; a bad file pushes nothing | A bare title |
| Require both options | Better pull request text | UC-F6-04 does not say they are required |

**Trade-off:** plain default text.

**Revisit when:** the specification gives defaults.

## <a id="d15"></a>D15: Wiring the ticket finish

**Chosen:** not built · **Where:** [`src/hscaffold/module/board/publication/publication.py:305`](../../../src/hscaffold/module/board/publication/publication.py#L305) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Board command only | The roadmap row names no ticket module | UC-F6-04 says ticket commands call the same code |
| Reuse the finish code of T5.10 in [`src/hscaffold/module/ticket/finish`](../../../src/hscaffold/module/ticket/finish) | Existing code | The board module would import the ticket module |

**Trade-off:** two publication paths until a later ticket joins them.

**Revisit when:** a ticket owns the finish wiring.

## <a id="d16"></a>D16: The hooks of acceptance criterion 12

**Chosen:** rely on `GuardGitHook` · **Where:** [`src/hscaffold/module/rule/hook/guard/git/git.py:20`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L20) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing guard | Already tested in [`tests/module/rule/hook/guard/git/test_git.py`](../../../tests/module/rule/hook/guard/git/test_git.py) | Behaviour on Windows stays open (Q10) |
| A new hook | Owned by this ticket | Duplicates the guard, outside the ticket's areas |

**Trade-off:** no new proof in this ticket.

**Revisit when:** Q10 is answered.

## <a id="d17"></a>D17: The second K06 attempt

**Chosen:** reuse the first attempt's patch after checking it · **Where:** [`src/hscaffold/module/board/publication/branch/branch.py`](../../../src/hscaffold/module/board/publication/branch/branch.py) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | The code already met the brief and every check passed | Relies on the check |
| Write again | Fresh reading | Rewrites working code |

**Trade-off:** none found.

**Revisit when:** not applicable.

## <a id="d18"></a>D18: The stand-in host

**Chosen:** one `StandInHost` taking the identity and capabilities of each real adapter · **Where:** [`tests/module/board/publication/publication/stand_in_host.py:30-65`](../../../tests/module/board/publication/publication/stand_in_host.py#L30-L65) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ One class | Small and offline | Does not exercise each adapter's HTTP behaviour, which the adapters' tests cover |
| Three classes | Room for host quirks | Repetition |
| Real adapters on a local server | Exercises HTTP | Much more set-up |

**Trade-off:** less realism.

**Revisit when:** a defect comes from the flow and an adapter together.

## <a id="d19"></a>D19: Recording calls

**Chosen:** override the public operations, reserved ones included · **Where:** [`tests/module/board/publication/publication/stand_in_host.py:91-113`](../../../tests/module/board/publication/publication/stand_in_host.py#L91-L113) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Public overrides | An agent's reserved call is recorded even though the guard refuses it | Verbose |
| Record in private hooks | Shorter | A refused reserved call would not show |

**Trade-off:** verbosity.

**Revisit when:** the base class offers a call log.

## <a id="d20"></a>D20: Pushing in tests

**Chosen:** a real push to a bare `origin` · **Where:** [`tests/module/board/publication/publication/stand_in_host.py:74`](../../../tests/module/board/publication/publication/stand_in_host.py#L74) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Real push | Proves the branch reaches the remote, or not | Slower |
| Record only | Fast | Proves nothing about Git |

**Trade-off:** run time.

**Revisit when:** the tests become slow.

## <a id="d21"></a>D21: Where the tests import the flow

**Chosen:** in the test files only · **Where:** [`tests/module/board/publication/publication/test_host.py:38`](../../../tests/module/board/publication/publication/test_host.py#L38) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Test files | [`tests/module/board/publication/publication/conftest.py`](../../../tests/module/board/publication/publication/conftest.py) loads before the code exists | A `_publish` helper in each class |
| A fixture in conftest | No repeat | Collection errors name conftest, not the tests |

**Trade-off:** small repetition.

**Revisit when:** the helpers diverge or grow.

## <a id="d22"></a>D22: The table of the error tests

**Chosen:** one `EXPECTED_CODES` table including the base · **Where:** [`tests/module/board/publication/exception/test_publication_errors.py:21`](../../../tests/module/board/publication/exception/test_publication_errors.py#L21) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ One table | Shorter, no list concatenation | The base is checked as a subclass of itself |
| Base added per case, as [`tests/module/board/release/exception/test_release_errors.py`](../../../tests/module/board/release/exception/test_release_errors.py) does | No trivial case | Longer |

**Trade-off:** one trivial case.

**Revisit when:** the base needs different checks.

## <a id="d23"></a>D23: The export test

**Chosen:** one equality on `__all__` · **Where:** [`tests/module/board/publication/exception/test_publication_errors.py:57`](../../../tests/module/board/publication/exception/test_publication_errors.py#L57) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ One test | Also catches duplicates | The name does not say whether order or content failed |
| Two tests, as in the release tests | Precise names | Duplicates can pass a set check |

**Trade-off:** diagnosis comes from the assertion output.

**Revisit when:** not expected.

## <a id="d24"></a>D24: Names of the renamed branches

**Chosen:** `release/stable` and `feature/integration` · **Where:** [`tests/module/board/publication/branch/test_branch.py:46-52`](../../../tests/module/board/publication/branch/test_branch.py#L46-L52) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Prefixed names | Show that `check` reads the configured names | Unusual |
| `trunk` and `integration` | Natural | Refused by the prefix rule anyway |

**Trade-off:** odd names.

**Revisit when:** not expected.

## <a id="d25"></a>D25: The folder that is no repository

**Chosen:** set `GIT_CEILING_DIRECTORIES` · **Where:** [`tests/module/board/publication/branch/test_branch.py:104`](../../../tests/module/board/publication/branch/test_branch.py#L104) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Set it | Independent of where pytest puts temporary folders | One more line |
| Trust `tmp_path` | Shorter | Fails inside a repository |

**Trade-off:** one line.

**Revisit when:** not expected.

## <a id="d26"></a>D26: Git helpers of the rule test

**Chosen:** methods of the test class, identity, signing and hooks set per command · **Where:** [`tests/module/board/publication/branch/test_branch.py:24-35`](../../../tests/module/board/publication/branch/test_branch.py#L24-L35) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Class methods | The task could change only this file; the machine's Git settings cannot break the commit | Not shared |
| `helpers.py` and `conftest.py` | Shared | Outside the task's file |
| The machine's Git settings | Shorter | Fails without an identity or with signing |

**Trade-off:** no sharing.

**Revisit when:** a second test class needs them.

## <a id="d27"></a>D27: Building `GitConfig` in a test

**Chosen:** `model_validate` with kebab-case keys · **Where:** [`tests/module/board/publication/branch/test_branch.py:19-22`](../../../tests/module/board/publication/branch/test_branch.py#L19-L22) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | Builds the model as the configuration file does | The host is the string `plain` |
| Keyword arguments, as the brief words it | Uses the enum | Raises an unknown-key error: the model accepts only aliases |

**Trade-off:** a string in place of the enum.

**Revisit when:** the model accepts field names.

## <a id="d28"></a>D28: What the command refusal test asserts

**Chosen:** `SEPublicationBranchRefused`, a non-zero code and an empty remote · **Where:** [`tests/command/board/publish/test_publish.py:60-62`](../../../tests/command/board/publish/test_publish.py#L60-L62) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Type too | An unrelated crash cannot pass | Depends on the package another task writes |
| Exit code only | Only the command module is missing at first | Any crash passes |

**Trade-off:** a cross-task dependency.

**Revisit when:** not expected.

## <a id="d29"></a>D29: The refused branches in the command test

**Chosen:** one parametrised test · **Where:** [`tests/command/board/publish/test_publish.py:44-49`](../../../tests/command/board/publish/test_publish.py#L44-L49) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | Less repetition, as [AGENT.md](../../../AGENT.md) asks | Criteria 4 and 5 show only as case ids |
| One test each | Names per criterion | Duplication |

**Trade-off:** less explicit names.

**Revisit when:** the cases start to differ.

## <a id="d30"></a>D30: The plain Git command test

**Chosen:** also compare the remote commit with the local one · **Where:** [`tests/command/board/publish/test_publish.py:80`](../../../tests/command/board/publish/test_publish.py#L80) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare commits | Proves the work was pushed | A little more than the brief asks |
| Branch name only | As asked | A stale branch would pass |

**Trade-off:** one more assertion.

**Revisit when:** not expected.

## <a id="d31"></a>D31: Describing the flow in the README

**Chosen:** a Mermaid flowchart and ten steps with classes and exit codes · **Where:** [`src/hscaffold/module/board/README.md:277`](../../../src/hscaffold/module/board/README.md#L277) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and steps | Shows every refusal and degradation at once; steps follow the code | Longer |
| Sequence diagram | Shows the host calls | Splits branches across participants |
| Prose only | Short | A README needs a diagram (TKT-29) |

**Trade-off:** length.

**Revisit when:** the flow changes.

## <a id="d32"></a>D32: The class diagram

**Chosen:** add the two classes to the board diagram · **Where:** [`src/hscaffold/module/board/README.md:447-458`](../../../src/hscaffold/module/board/README.md#L447-L458) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One diagram | Every board flow in one place | Longer |
| Its own README | Smaller | A new page |
| Only `BranchPublication` | Smaller | The brief asked for both |

**Trade-off:** a longer diagram.

**Revisit when:** the diagram stops being readable.

## <a id="d33"></a>D33: The credential sentence in the README

**Chosen:** say the error is raised after the push, and that a push refusal is the host's own · **Where:** [`src/hscaffold/module/board/README.md:336-339`](../../../src/hscaffold/module/board/README.md#L336-L339) · **Source:** K09, after the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Correct the sentence | The page matches the code | The push behaviour is unchanged |
| Catch credential errors in `_push` | One message for all | Code outside the task's files |
| Only add a note | Smallest edit | Leaves a wrong sentence |

**Trade-off:** a store-missing credential during the push is not named (follow-up).

**Revisit when:** the push errors are mapped.

## <a id="d34"></a>D34: The status note of the command README

**Chosen:** a sentence in the board paragraph and a paragraph in the Board section · **Where:** [`src/hscaffold/command/README.md:57-61`](../../../src/hscaffold/command/README.md#L57-L61) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit the board lines | Keeps clear of the edits of T3.12 on the same page | A dense paragraph |
| A separate section | Easier to find | More of the page changed |
| Rewrite the paragraph | Cleaner | Larger conflict surface |

**Trade-off:** readability.

**Revisit when:** T3.12 is merged and the note is rewritten.

## <a id="d35"></a>D35: Diagram, table and tree of the command README

**Chosen:** update all three · **Where:** [`src/hscaffold/command/README.md:295-299`](../../../src/hscaffold/command/README.md#L295-L299), [`src/hscaffold/command/README.md:803`](../../../src/hscaffold/command/README.md#L803), [`src/hscaffold/command/README.md:843`](../../../src/hscaffold/command/README.md#L843) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Update all | They match the code | The diagram edge is hand-written |
| Leave the diagram | Smaller change | It would omit the command |
| A separate diagram | Isolated | Splits the command tree |

**Trade-off:** manual upkeep.

**Revisit when:** the diagram is generated.

## <a id="d36"></a>D36: Exit codes in the command README

**Chosen:** say the command leaves with the module's code, list none · **Where:** [`src/hscaffold/command/README.md:707-711`](../../../src/hscaffold/command/README.md#L707-L711) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Delegate | The task was not to invent codes it could not see in the command | The reader opens the module page |
| List them, as for `prune` | Complete | The task's view of the command did not show them |

**Trade-off:** less detail here; the codes are in the module README ([`src/hscaffold/module/board/README.md:309-339`](../../../src/hscaffold/module/board/README.md#L309-L339)).

**Revisit when:** the command README is next edited.

## 📝 Assumptions behind the choices

None.
