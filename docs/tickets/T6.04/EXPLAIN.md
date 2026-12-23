# T6.04: Publish a branch with its automerge pull request

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A new command, `hscaffold board publish [--title <title>] [--body-file <file>]`, pushes the checked-out branch and opens its pull request with the automerge label, or reuses the open one.
- It refuses, before any push, the long-lived branches, the shared `feature/tickets` branch, any name outside the GitFlow prefixes, and a detached HEAD.
- A release or hotfix branch goes to the main branch, and a feature or bugfix branch to the development branch.
- On plain Git it pushes only, and prints the two commands a person types to merge.
- It never merges: the host's automerge does that once CI passes.

## ⚙️ How it works

1. **Register the command:** the `board` group creates and registers `PublishCommand`, in [`src/hscaffold/command/board/board.py:69`](../../../src/hscaffold/command/board/board.py#L69).
2. **Run it:** the command holds no logic. It runs the flow once with `asyncio.run` and leaves with the code the flow returns, in [`src/hscaffold/command/board/publish.py:78-79`](../../../src/hscaffold/command/board/publish.py#L78-L79).
3. **Load the configuration and the body:** the flow loads `harness.yaml` (refused when unusable or when the board module is off) and then reads the body file, before any Git or host call, in [`src/hscaffold/module/board/publication/publication.py:321-322`](../../../src/hscaffold/module/board/publication/publication.py#L321-L322). The body reader is at [`src/hscaffold/module/board/publication/publication.py:115-134`](../../../src/hscaffold/module/board/publication/publication.py#L115-L134).
4. **Read the branch:** `git symbolic-ref` reads it, and a Git failure (detached HEAD, no repository) becomes a branch refusal, in [`src/hscaffold/module/board/publication/branch/branch.py:93-112`](../../../src/hscaffold/module/board/publication/branch/branch.py#L93-L112).
5. **Refuse or accept it:** one `if`/`elif` chain picks the reason, then one place logs and raises, in [`src/hscaffold/module/board/publication/branch/branch.py:52-78`](../../../src/hscaffold/module/board/publication/branch/branch.py#L52-L78).
6. **Choose the base, the title, the host and the label:** the base comes from the prefix ([`src/hscaffold/module/board/publication/branch/branch.py:80-91`](../../../src/hscaffold/module/board/publication/branch/branch.py#L80-L91)). The title defaults to the branch name, the adapter is built for an agent caller, and the label defaults to `automerge`, in [`src/hscaffold/module/board/publication/publication.py:326-329`](../../../src/hscaffold/module/board/publication/publication.py#L326-L329).
7. **Push:** a reserved branch is a refusal and a failed push stops the run with Git's message. A host that cannot push prints a warning and the run ends with success, in [`src/hscaffold/module/board/publication/publication.py:191-205`](../../../src/hscaffold/module/board/publication/publication.py#L191-L205).
8. **Plain Git:** after the branch and base lines, a host without pull requests gets the merge commands and nothing else, in [`src/hscaffold/module/board/publication/publication.py:332-336`](../../../src/hscaffold/module/board/publication/publication.py#L332-L336) and [`src/hscaffold/module/board/publication/publication.py:146-159`](../../../src/hscaffold/module/board/publication/publication.py#L146-L159).
9. **Find or open the pull request:** an open one is reused, so a second run opens none. A refusal or a silent host says the branch stays pushed, in [`src/hscaffold/module/board/publication/publication.py:225-244`](../../../src/hscaffold/module/board/publication/publication.py#L225-L244).
10. **Label it:** when the host has labels and the pull request lacks it, the label is ensured and then applied, in [`src/hscaffold/module/board/publication/publication.py:257-275`](../../../src/hscaffold/module/board/publication/publication.py#L257-L275).
11. **Turn automerge on:** where the host has it. A host with neither labels nor automerge gets the "will not merge by itself" warning, in [`src/hscaffold/module/board/publication/publication.py:287-299`](../../../src/hscaffold/module/board/publication/publication.py#L287-L299).
12. **Report:** a missing or refused credential in steps 9 to 11 becomes a message that names `hscaffold credentials set`; otherwise the address is printed, in [`src/hscaffold/module/board/publication/publication.py:337-351`](../../../src/hscaffold/module/board/publication/publication.py#L337-L351).

```mermaid
sequenceDiagram
    participant C as PublishCommand
    participant F as BranchPublication
    participant R as PublicationBranch
    participant H as GitHostAdapter
    C->>F: publish()
    F->>R: current(), check(), base()
    F->>H: push_branch
    F->>H: find_pull_request
    F->>H: open_pull_request (when none)
    F->>H: ensure_label, label_pull_request (when lacking)
    F->>H: enable_automerge
    F-->>C: exit code
```

The hooks' refusal of a direct push to a long-lived branch (acceptance criterion 12) needed no new code: it is the existing guard, [`src/hscaffold/module/rule/hook/guard/git/git.py:20`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L20).

## 🧱 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [57-61](../../../src/hscaffold/command/README.md#L57), [65](../../../src/hscaffold/command/README.md#L65), [295-296](../../../src/hscaffold/command/README.md#L295), [299](../../../src/hscaffold/command/README.md#L299), [707-711](../../../src/hscaffold/command/README.md#L707), [803](../../../src/hscaffold/command/README.md#L803), [843](../../../src/hscaffold/command/README.md#L843), [964](../../../src/hscaffold/command/README.md#L964), [1089-1093](../../../src/hscaffold/command/README.md#L1089), [1222](../../../src/hscaffold/command/README.md#L1222) | +23 | −2 |
| [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py) | Modified | [13](../../../src/hscaffold/command/board/board.py#L13), [26](../../../src/hscaffold/command/board/board.py#L26), [44](../../../src/hscaffold/command/board/board.py#L44), [69](../../../src/hscaffold/command/board/board.py#L69) | +4 | −0 |
| [`src/hscaffold/command/board/publish.py`](../../../src/hscaffold/command/board/publish.py) | Added | [1-79](../../../src/hscaffold/command/board/publish.py#L1) | +79 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [14-16](../../../src/hscaffold/module/board/README.md#L14), [25-26](../../../src/hscaffold/module/board/README.md#L25), [58](../../../src/hscaffold/module/board/README.md#L58), [277-345](../../../src/hscaffold/module/board/README.md#L277), [447-458](../../../src/hscaffold/module/board/README.md#L447), [633-636](../../../src/hscaffold/module/board/README.md#L633), [644-645](../../../src/hscaffold/module/board/README.md#L644), [removed after 67](../../../src/hscaffold/module/board/README.md#L67) | +93 | −6 |
| [`src/hscaffold/module/board/publication/__init__.py`](../../../src/hscaffold/module/board/publication/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/publication/branch/__init__.py`](../../../src/hscaffold/module/board/publication/branch/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/publication/branch/branch.py`](../../../src/hscaffold/module/board/publication/branch/branch.py) | Added | [1-112](../../../src/hscaffold/module/board/publication/branch/branch.py#L1) | +112 | −0 |
| [`src/hscaffold/module/board/publication/exception/__init__.py`](../../../src/hscaffold/module/board/publication/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/module/board/publication/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/module/board/publication/exception/publication_errors.py`](../../../src/hscaffold/module/board/publication/exception/publication_errors.py) | Added | [1-78](../../../src/hscaffold/module/board/publication/exception/publication_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/module/board/publication/publication.py`](../../../src/hscaffold/module/board/publication/publication.py) | Added | [1-351](../../../src/hscaffold/module/board/publication/publication.py#L1) | +351 | −0 |
| [`tests/command/board/publish/test_publish.py`](../../../tests/command/board/publish/test_publish.py) | Added | [1-82](../../../tests/command/board/publish/test_publish.py#L1) | +82 | −0 |
| [`tests/module/board/publication/branch/test_branch.py`](../../../tests/module/board/publication/branch/test_branch.py) | Added | [1-111](../../../tests/module/board/publication/branch/test_branch.py#L1) | +111 | −0 |
| [`tests/module/board/publication/exception/test_publication_errors.py`](../../../tests/module/board/publication/exception/test_publication_errors.py) | Added | [1-60](../../../tests/module/board/publication/exception/test_publication_errors.py#L1) | +60 | −0 |
| [`tests/module/board/publication/publication/conftest.py`](../../../tests/module/board/publication/publication/conftest.py) | Added | [1-94](../../../tests/module/board/publication/publication/conftest.py#L1) | +94 | −0 |
| [`tests/module/board/publication/publication/stand_in_host.py`](../../../tests/module/board/publication/publication/stand_in_host.py) | Added | [1-222](../../../tests/module/board/publication/publication/stand_in_host.py#L1) | +222 | −0 |
| [`tests/module/board/publication/publication/test_failure.py`](../../../tests/module/board/publication/publication/test_failure.py) | Added | [1-131](../../../tests/module/board/publication/publication/test_failure.py#L1) | +131 | −0 |
| [`tests/module/board/publication/publication/test_host.py`](../../../tests/module/board/publication/publication/test_host.py) | Added | [1-218](../../../tests/module/board/publication/publication/test_host.py#L1) | +218 | −0 |
| [`tests/module/board/publication/publication/test_plain.py`](../../../tests/module/board/publication/publication/test_plain.py) | Added | [1-60](../../../tests/module/board/publication/publication/test_plain.py#L1) | +60 | −0 |
| [`tests/module/board/publication/publication/test_refusal.py`](../../../tests/module/board/publication/publication/test_refusal.py) | Added | [1-85](../../../tests/module/board/publication/publication/test_refusal.py#L1) | +85 | −0 |
| **19 files** | | | **+1824** | **−8** |
<!-- /changes -->

- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), lines [`57-61`](../../../src/hscaffold/command/README.md#L57-L61), [`295-299`](../../../src/hscaffold/command/README.md#L295-L299) and [`707-711`](../../../src/hscaffold/command/README.md#L707-L711): the command in the status note, diagram, tables, tree and examples.
- [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py), lines [`44`](../../../src/hscaffold/command/board/board.py#L44) and [`69`](../../../src/hscaffold/command/board/board.py#L69): the group creates and registers the new command.
- [`src/hscaffold/command/board/publish.py`](../../../src/hscaffold/command/board/publish.py), lines [`64-79`](../../../src/hscaffold/command/board/publish.py#L64-L79): the Typer command and its two options.
- [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md), lines [`277-345`](../../../src/hscaffold/module/board/README.md#L277-L345) and [`447-458`](../../../src/hscaffold/module/board/README.md#L447-L458): how a branch is published, and the two classes in the diagram.
- The package files [`src/hscaffold/module/board/publication/__init__.py`](../../../src/hscaffold/module/board/publication/__init__.py) and [`src/hscaffold/module/board/publication/branch/__init__.py`](../../../src/hscaffold/module/board/publication/branch/__init__.py): empty.
- [`src/hscaffold/module/board/publication/branch/branch.py`](../../../src/hscaffold/module/board/publication/branch/branch.py), lines [`15-112`](../../../src/hscaffold/module/board/publication/branch/branch.py#L15-L112): the GitFlow rule, `PublicationBranch`.
- [`src/hscaffold/module/board/publication/exception/publication_errors.py`](../../../src/hscaffold/module/board/publication/exception/publication_errors.py), lines [`11-78`](../../../src/hscaffold/module/board/publication/exception/publication_errors.py#L11-L78), re-exported by [`src/hscaffold/module/board/publication/exception/__init__.py`](../../../src/hscaffold/module/board/publication/exception/__init__.py): the seven errors and their exit codes.
- [`src/hscaffold/module/board/publication/publication.py`](../../../src/hscaffold/module/board/publication/publication.py), lines [`305-351`](../../../src/hscaffold/module/board/publication/publication.py#L305-L351): the flow, with its helpers above.
- [`tests/command/board/publish/test_publish.py`](../../../tests/command/board/publish/test_publish.py): the command end to end on plain Git.
- [`tests/module/board/publication/branch/test_branch.py`](../../../tests/module/board/publication/branch/test_branch.py) and [`tests/module/board/publication/exception/test_publication_errors.py`](../../../tests/module/board/publication/exception/test_publication_errors.py): the rule and the errors.
- [`tests/module/board/publication/publication/conftest.py`](../../../tests/module/board/publication/publication/conftest.py) and [`tests/module/board/publication/publication/stand_in_host.py`](../../../tests/module/board/publication/publication/stand_in_host.py): a real repository with a bare remote, and a host with no network that records its calls.
- [`tests/module/board/publication/publication/test_host.py`](../../../tests/module/board/publication/publication/test_host.py), [`tests/module/board/publication/publication/test_failure.py`](../../../tests/module/board/publication/publication/test_failure.py), [`tests/module/board/publication/publication/test_plain.py`](../../../tests/module/board/publication/publication/test_plain.py) and [`tests/module/board/publication/publication/test_refusal.py`](../../../tests/module/board/publication/publication/test_refusal.py): the flow on each host, its failures, plain Git and the refusals.

## 🧪 How to test it

```bash
uv run --all-packages pytest tests/module/board/publication -n 2
uv run --all-packages pytest tests/command/board/publish -n 2
uv run hscaffold board publish --help
```

The first runs the rule, the errors and the flow on stand-in hosts. The second runs the command on plain Git with a bare remote. The third shows the two options.

## 🔗 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed.
- [Merge onto develop](tests-evidences/onto-develop.txt): passed.
- [Ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [Ruff format](tests-evidences/ruff-format.txt): 17 files already formatted.
- [Mypy](tests-evidences/mypy.txt): no issues in 5156 source files.
- [Pytest](tests-evidences/pytest.txt): 33608 passed, 58 skipped, 1 warning.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): passed.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Planner facts](tests-evidences/planner-facts.md): the facts gathered for the plan.

## 📝 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/board/publication/publication.py:346`](../../../src/hscaffold/module/board/publication/publication.py#L346) | `SEPublicationCredentialMissing` always says "the pull request could not be opened", even when raised from the label or automerge step, after the pull request exists. Make the cause name the step, or say "could not be completed". |
| [`src/hscaffold/module/board/publication/publication.py:233`](../../../src/hscaffold/module/board/publication/publication.py#L233) | `_find_or_open` lets `SEGitHostNotFoundError` from `find_pull_request` or `open_pull_request` pass through unchanged, so the person is not told that the branch stays pushed. Consider mapping it to `SEPublicationPullRequestRefused`, as for a refused or unreachable host. |
| [`src/hscaffold/module/board/publication/publication.py:297`](../../../src/hscaffold/module/board/publication/publication.py#L297) | A host with labels but no automerge whose `label_pull_request` degrades never prints "will not merge by itself". Consider printing it whenever neither the label nor the automerge setting was applied. |
| [`src/hscaffold/module/board/publication/publication.py:261`](../../../src/hscaffold/module/board/publication/publication.py#L261) | The use case ensures the label before it opens the pull request; the code calls `ensure_label` afterwards. The result is the same. Align it, or keep the choice recorded in [IMPLEMENTATION.md](IMPLEMENTATION.md). |
| [`src/hscaffold/module/board/README.md:14-16`](../../../src/hscaffold/module/board/README.md#L14-L16) | The header says the roadmap on the project-management tool comes later in P6, but the `board create` command of T6.01 is already built. Update the sentence. |
| [`src/hscaffold/command/README.md:65`](../../../src/hscaffold/command/README.md#L65) | "Only these four commands of the group are built" sits beside `branches`, `prune`, `create` and `publish`, with `release` registered at top level. Check the count and name the commands so that the number cannot drift. |
| [`src/hscaffold/module/board/README.md:336-339`](../../../src/hscaffold/module/board/README.md#L336-L339) | A credential refused during the push surfaces as the host's own error; one missing from the store surfaces as a `SECredentialError`, raised by the credential store. The wording could name both. |
