# 🎫 T9.63: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A lesson is one generated page that only its command writes, closed only with its proof ([REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md); acceptance criteria 1 to 7 of [TICKET.md](TICKET.md)).
- Icons come from the one list, and pages without icons still pass `spec check` ([REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), criteria 8 and 9).
- The same input writes the same bytes on every system ([Platforms](../../specs/05-non-functional/platforms.md#measure)).
- The bootstrap's records move into the engine ([D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).
- The command class holds no logic, layers only call downwards, and every file and folder follows [`AGENT.md`](../../../AGENT.md).
- No file of T9.18, then open, could be touched ([planner facts](tests-evidences/planner-facts.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where lessons are stored | The generated page is the only store, parsed back strictly and compared with a re-render | A data file rendered into the page | A strict parser to maintain |
| [📜 D2](#d2) | How a closed lesson's test is proved | Each test must be a file and a `test` enforcer of one of the rules the lesson names | Any rule of the registry | Rules must be named |
| [📜 D3](#d3) | What happens to the icons check | A separate `PageIconCheck`, run by `rule check` on the lessons page only; `spec check` keeps its verdict | Fail `spec check` | Other pages are not checked |
| [📜 D4](#d4) | Which files are searched for citations | The rule index, the rule pages folder and every Markdown file below a `skills` or `agents` folder | Every Markdown file | Citations elsewhere are not seen |
| [📜 D5](#d5) | How the project is walked | `os.walk`, pruning the skipped folder names before descending | `rglob` and filter | One more walker |
| [📜 D6](#d6) | Whether to prune directly below a citing folder | Never prune the direct children of a `skills` or `agents` folder | Prune at every depth | Dependency folders there are read |
| [📜 D7](#d7) | How a refused close is reported | Print each gap and a refusal line, and return exit code 1 without writing | Raise an error | Two failure paths |
| [📜 D8](#d8) | Lesson IDs | `L-<nn>` with at least two digits, the next number being the highest plus one | Unpadded IDs | Clash possible on merge |
| [📜 D9](#d9) | What `list --open` leaves out | Only closed lessons; `worked-around` and `by-design` are printed, and the README says so | Only status `open` | Name is loose |
| [📜 D10](#d10) | Kind of the three commands | `terminal` catalogue entries, with no skill | A skill each | No skill |
| [📜 D11](#d11) | When `rule check` runs the lessons check | Only when every rule is checked, never for `--only` | Also with `--only` | `--only` skips it |
| [📜 D12](#d12) | Icons of the page and of its statuses | Entries of the one list by meaning: rule, how-to-read, summary, contents, not-started, warning, done, information | New icons | Loose meanings |
| [📜 D13](#d13) | How the Test and Rule parts are written | Names in backticks, with no link to the rule page | Relative links | Not clickable |
| [📜 D14](#d14) | The manual's lesson section | Three console blocks (`add`, `update` and `list` help) under 'Record the lessons', with none for the group | Prose only | Longer page |
| [📜 D15](#d15) | How the manual counts the `rule` commands | 'six commands and two groups' | Omit the count | Count is wrong |
| [📜 D16](#d16) | The icon check's edge in the README diagram | The edge points at the lessons page node | A generated-pages node | Folder walk not shown |
| [📜 D17](#d17) | Which reader the conf README links for the lesson template | `LessonPageFile` | Link `LessonLog` | Flow not mentioned |
| [📜 D18](#d18) | How the command README describes `LessonLog`'s collaborators | `LessonPageFile` and `LessonProof`, with `LessonCheck` running only in `rule check` | Only fix the link | Longer paragraph |

## <a id="d1"></a>📜 D1: Where lessons are stored

**Chosen:** The generated page is the only store, parsed back strictly and compared with a re-render · **Where:** [`src/hscaffold/module/rule/lesson/page/page.py:285-350`](../../../src/hscaffold/module/rule/lesson/page/page.py#L285-L350) · **Source:** plan (K11), read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ The page is the only store | [REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) asks for one generated page that only its command writes and checks; a hand edit is caught by the parse or by the re-render comparison in [`src/hscaffold/module/rule/lesson/check/check.py:96-97`](../../../src/hscaffold/module/rule/lesson/check/check.py#L96-L97). | A regular-expression parser to maintain; any change of the page shape makes existing pages unreadable. |
| A data file as the source, the page rendered from it | Parsing would be trivial. | A second file the specifications do not name, and the page could drift from it. |

**Trade-off:** Robustness of parsing is traded for having one file. It is what the requirement asks.

**Revisit when:** the page shape has to change once projects hold lessons.

## <a id="d2"></a>📜 D2: How a closed lesson's test is proved

**Chosen:** Each test must be a file and a `test` enforcer of one of the rules the lesson names · **Where:** [`src/hscaffold/module/rule/lesson/proof/proof.py:105-112`](../../../src/hscaffold/module/rule/lesson/proof/proof.py#L105-L112) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Listed by one of the lesson's rules | Criterion 2 of [REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) asks for a rule whose enforcers list the test; it ties the rule to the test. | The rules must be named on the lesson, and a test is given as a file path. |
| Listed by any rule of the registry | Fewer options to give. | The lesson could name a rule unrelated to its test. |

**Trade-off:** A stricter close for one more option to type. `rule check` judges the same proof again for every closed lesson.

**Revisit when:** tests need to be named more finely than by file.

## <a id="d3"></a>📜 D3: What happens to the icons check

**Chosen:** A separate `PageIconCheck`, run by `rule check` on the lessons page only; `spec check` keeps its verdict · **Where:** [`src/hscaffold/module/rule/icon/icon.py:17-41`](../../../src/hscaffold/module/rule/icon/icon.py#L17-L41) · **Source:** plan assumption (from TICKET.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate check | Criterion 9 of [REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) says a page without icons still passes `spec check`. | No command checks other generated documents: `inspect` has no caller, so checking specification and ticket pages is left for a later ticket. |
| Report missing icons in `spec check` | The parity test expected it to fail. | Contradicts criterion 9. |

**Trade-off:** Narrower coverage now in exchange for not breaking a written criterion.

**Revisit when:** the specifications name the command that checks the other generated documents.

## <a id="d4"></a>📜 D4: Which files are searched for citations

**Chosen:** The rule index, the rule pages folder and every Markdown file below a `skills` or `agents` folder · **Where:** [`src/hscaffold/module/rule/lesson/check/check.py:120-142`](../../../src/hscaffold/module/rule/lesson/check/check.py#L120-L142) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Those three places | Criterion 4 names a rule, a skill or an agent; needs no Git. | The specifications do not say where a project keeps them, so this is an assumption. |
| Every Markdown file of the project | Nothing missed. | Would read documentation and third-party files that are not the harness. |

**Trade-off:** A citation elsewhere is not seen.

**Revisit when:** the specifications say where the harness lives.

## <a id="d5"></a>📜 D5: How the project is walked

**Chosen:** `os.walk`, pruning the skipped folder names before descending · **Where:** [`src/hscaffold/module/rule/lesson/check/check.py:104-118`](../../../src/hscaffold/module/rule/lesson/check/check.py#L104-L118) · **Source:** FIX-K13+K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `os.walk` with pruning | Dependency trees are never listed, and a vendored skill can no longer fail the check. | One more small walker; narrows what K13 pinned, to be approved by the person. |
| `rglob` then filter | Less code. | Still lists every dependency tree. |
| Reuse the walker of `SpecInventory` or `SpecImpact` | No new walker. | `SpecInventory` also skips hidden and test folders, which would drop `.claude/` and `.harness/`. |

**Trade-off:** A little duplication for speed and correctness.

**Revisit when:** a shared walker with configurable skips exists.

## <a id="d6"></a>📜 D6: Whether to prune directly below a citing folder

**Chosen:** Never prune the direct children of a `skills` or `agents` folder · **Where:** [`src/hscaffold/module/rule/lesson/check/check.py:111-116`](../../../src/hscaffold/module/rule/lesson/check/check.py#L111-L116) · **Source:** FIX-K13+K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Do not prune them | A skill named `build` or `dist` is still checked instead of passing silently. | `skills/node_modules` or `agents/.venv` would be read (follow-up). |
| Prune the skipped names at every depth | Simpler, and matches the fix text read literally. | A real skill of such a name would be skipped silently. |

**Trade-off:** A rare over-read rather than a silent miss.

**Revisit when:** the follow-up exempting only real skill names is taken up.

## <a id="d7"></a>📜 D7: How a refused close is reported

**Chosen:** Print each gap and a refusal line, and return exit code 1 without writing · **Where:** [`src/hscaffold/module/rule/lesson/lesson.py:187-193`](../../../src/hscaffold/module/rule/lesson/lesson.py#L187-L193) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Print and return 1 | Criterion 2 asks for exit 1 and no change; every gap is shown at once. | The refusal is not an exception, unlike the other failures of the flow. |
| Raise a `SERuleLessonError` | One path for failures. | An error carries one cause and action, not the list of gaps. |

**Trade-off:** Two ways of failing in one flow.

**Revisit when:** another caller needs the refusal as a value.

## <a id="d8"></a>📜 D8: Lesson IDs

**Chosen:** `L-<nn>` with at least two digits, the next number being the highest plus one · **Where:** [`src/hscaffold/module/rule/lesson/lesson.py:131`](../../../src/hscaffold/module/rule/lesson/lesson.py#L131) · **Source:** plan assumption, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Highest plus one, padded | As the bootstrap writes them; IDs are never reused while the page keeps every lesson, and a citation `L-1` matches by number. | Two branches that each add a lesson pick the same number, which `rule check` then reports. |
| Unpadded `L-<n>` | Matches the wording of the requirement literally. | Differs from the bootstrap's lessons. |

**Trade-off:** A possible clash on merge, caught by the check.

**Revisit when:** lessons are added often on parallel branches.

## <a id="d9"></a>📜 D9: What `list --open` leaves out

**Chosen:** Only closed lessons; `worked-around` and `by-design` are printed, and the README says so · **Where:** [`src/hscaffold/module/rule/lesson/lesson.py:213`](../../../src/hscaffold/module/rule/lesson/lesson.py#L213) · **Source:** plan assumption, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Every lesson not closed | Criterion 5 of [REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) reads literally so. | `--open` also shows lessons whose status is not `open`. |
| Only status `open` | Matches the word of the option. | Contradicts the criterion; a README saying so would not match the code. |
| Keep the README's open-only wording (K17) | No edit. | It did not describe the code, see [`src/hscaffold/module/rule/README.md:827-829`](../../../src/hscaffold/module/rule/README.md#L827-L829). |

**Trade-off:** The option name is a little loose.

**Revisit when:** the requirement is reworded.

## <a id="d10"></a>📜 D10: Kind of the three commands

**Chosen:** `terminal` catalogue entries, with no skill · **Where:** [`src/hscaffold/conf/app.yaml:8387-8404`](../../../src/hscaffold/conf/app.yaml#L8387-L8404) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ `terminal` | What every session loads does not grow (BR-F7-02); the parity test only needs a catalogue name holding `lesson`. | An AI tool has no skill for them. |
| `person`, with a skill each | Discoverable from an AI tool. | Three more skills loaded by every session. |

**Trade-off:** Less discoverable, cheaper.

**Revisit when:** the person asks to run them as skills.

## <a id="d11"></a>📜 D11: When `rule check` runs the lessons check

**Chosen:** Only when every rule is checked, never for `--only` · **Where:** [`src/hscaffold/module/rule/check/check.py:576-578`](../../../src/hscaffold/module/rule/check/check.py#L576-L578) · **Source:** plan (K14), read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole runs only | Same as the pack findings on the same lines; the lessons concern no single rule. | `--only` can pass while the page is broken. |
| Also with `--only` | Every run sees the page. | A targeted run would fail on something unrelated to the rule. |

**Trade-off:** A partial run is not a full verdict.

**Revisit when:** lessons need judging per rule.

## <a id="d12"></a>📜 D12: Icons of the page and of its statuses

**Chosen:** Entries of the one list by meaning: rule, how-to-read, summary, contents, not-started, warning, done, information · **Where:** [`src/hscaffold/module/rule/lesson/page/page.py:57-62`](../../../src/hscaffold/module/rule/lesson/page/page.py#L57-L62) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse existing entries | [REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) keeps one meaning per icon; the person approved the plan with this mapping. | `warning` and `information` are loose fits for worked around and by design. |
| Add new icons to the list | Exact meanings. | No new icon is chosen without the person. |

**Trade-off:** Looser meanings for no change to the list.

**Revisit when:** the person chooses icons for those two statuses.

## <a id="d13"></a>📜 D13: How the Test and Rule parts are written

**Chosen:** Names in backticks, with no link to the rule page · **Where:** [`src/hscaffold/module/rule/lesson/page/page.py:159-161`](../../../src/hscaffold/module/rule/lesson/page/page.py#L159-L161) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Backticks only | The rules folder and the page path are both configurable, so no link needs computing; the parser reads them back. | A reader cannot click through to a rule. |
| Relative links | Clickable. | Depends on two configurable paths. |

**Trade-off:** No navigation from the page.

**Revisit when:** readers ask for links.

## <a id="d14"></a>📜 D14: The manual's lesson section

**Chosen:** Three console blocks (`add`, `update` and `list` help) under 'Record the lessons', with none for the group · **Where:** [`docs/manual/f07-rules-and-enforcement.md:249-307`](../../../docs/manual/f07-rules-and-enforcement.md#L249-L307) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Three blocks | Console blocks are run and checked by the manual's test, so they stay exact. | Longer than prose. |
| A group block plus three | Shows the group help too. | One more block to keep exact. |
| Prose only | Shorter. | Unchecked, so it could drift. |

**Trade-off:** Length for exactness.

**Revisit when:** the manual's blocks stop being checked.

## <a id="d15"></a>📜 D15: How the manual counts the `rule` commands

**Chosen:** 'six commands and two groups' · **Where:** [`docs/manual/f07-rules-and-enforcement.md:18-19`](../../../docs/manual/f07-rules-and-enforcement.md#L18-L19) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Six commands and two groups | Keeps the existing pack wording and names the lesson group. | The count is wrong: the help lists five commands and two groups (follow-up). |
| Seven commands, `lesson` among them | One number. | `lesson` is a group, as `pack` is. |
| Omit the count | Cannot go stale. | Says less. |

**Trade-off:** The reviewer found the count wrong; it is left as a follow-up, not held against the merge (TKT-12).

**Revisit when:** the follow-up is applied.

## <a id="d16"></a>📜 D16: The icon check's edge in the README diagram

**Chosen:** The edge points at the lessons page node · **Where:** [`src/hscaffold/module/rule/README.md:202-203`](../../../src/hscaffold/module/rule/README.md#L202-L203) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Edge to the lessons page | Matches the code: `LessonCheck` is its only caller. | The diagram does not show that it can walk a folder. |
| Keep a generated-pages node | Shows the walking ability. | No command uses it. |
| Remove the icon node | Smaller diagram. | Hides a part of the check. |

**Trade-off:** Accuracy over completeness.

**Revisit when:** a command calls `inspect`.

## <a id="d17"></a>📜 D17: Which reader the conf README links for the lesson template

**Chosen:** `LessonPageFile` · **Where:** [`src/hscaffold/conf/README.md:296`](../../../src/hscaffold/conf/README.md#L296) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ `LessonPageFile` | It is the class that reads the template. | Says nothing of what `LessonLog` does with the page. |
| `LessonLog`'s file or name | Names the flow a reader meets first. | It only calls the reader, and would go stale if the wiring changed. |

**Trade-off:** Precision over narrative.

**Revisit when:** the template gets another reader.

## <a id="d18"></a>📜 D18: How the command README describes `LessonLog`'s collaborators

**Chosen:** `LessonPageFile` and `LessonProof`, with `LessonCheck` running only in `rule check` · **Where:** [`src/hscaffold/command/README.md:1092-1095`](../../../src/hscaffold/command/README.md#L1092-L1095) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the real collaborators | Matches the code path. | A longer paragraph. |
| Keep `LessonCheck` as its checker and only fix the link | Smaller edit. | `LessonLog` does not call `LessonCheck`. |

**Trade-off:** Length for accuracy.

**Revisit when:** the flow's collaborators change.

## 🧐 Assumptions behind the choices

- The citation check reads only the rule index, the rule pages folder and the Markdown files below a `skills` or `agents` folder, and never enters the folders of tools, dependencies or builds. The narrowing still needs the person's approval as a plan change: supports [D4](#d4), [D5](#d5) and [D6](#d6).
- The '(Proposed)' items of REQ-T07-12 are built as written: supports [D1](#d1) and [D8](#d8).
