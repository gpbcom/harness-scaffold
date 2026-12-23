# 🎫 T5.31: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No heading, state or listed item without its icon, and no icon used against the list ([TICKET.md](TICKET.md), criterion 1; [REQ-T07-09](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)).
- Words, IDs and links stay: only icons change, and a link to a heading that gains an icon still resolves (criteria 2 and 3; [D53](../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)).
- Pages and plans written before must keep passing the checks (criterion 6; [D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A harness command can run again and do nothing twice ([TKT-23](../../../docs/harness/rules/tkt-23.md)), and harness code follows the repository's coding rules ([TKT-33](../../../docs/harness/rules/tkt-33.md)).
- A rendered plan never changes its task graph ([TKT-3](../../../docs/harness/rules/tkt-3.md)).
- Open tickets are left as they are ([TICKET.md](TICKET.md), assumptions).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How to restyle hundreds of pages | A deterministic harness command | Editing the pages by hand | A tool to maintain |
| [📜 D2](#d2) | Where the icons and this repository's words live | The engine's list, plus an alias file without icons | A list of the harness's own | The harness depends on the engine's configuration |
| [📜 D3](#d3) | How pages written before keep passing | Match headings by their words, accept old values | Require the new form everywhere | Two forms to read |
| [📜 D4](#d4) | How links survive a new icon | An anchor tag only where a link needs it | A tag on every heading | A later link may need a tag added |
| [📜 D5](#d5) | How review headings are matched | One alias per review title | A pattern | Each new review title needs an alias |
| [📜 D6](#d6) | What the check and the comparison judge | The restyler's own result, and text without icons | A second statement of the rule | The comparison is lenient |
| [📜 D7](#d7) | How an open ticket's plan stays up to date | Compare views without icons | Render the open plans again | A wrong icon in a view passes `plan.py check` |
| [📜 D8](#d8) | The icon of "Note on the relayed request" | The review entry | The information entry | The heading is not marked as information |
| [📜 D9](#d9) | Output of the restyle on three plans | Keep what the command wrote | Undo by hand | Their checks no longer print what they did before |

## <a id="d1"></a>📜 D1: How to restyle hundreds of pages

**Chosen:** the command `icons.py restyle|check|same` · **Where:** [`.claude/scripts/bootstrap_harness/tickets/icons/commands/icons_command.py:215`](../../../.claude/scripts/bootstrap_harness/tickets/icons/commands/icons_command.py#L215) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A deterministic command | Running it again changes nothing (TKT-23); the same code checks the result and proves that only icons changed | A package of new code and tests in a harness that is removed after P5 |
| Editing the pages by hand | No code | The plan records a restyle of every specification page and ticket document; hand editing gives no repeatable check of criteria 1 and 2 |

**Trade-off:** code that lives only as long as the bootstrap harness, in exchange for a restyle that can be run again when tickets merge, as happened during this run.

**Revisit when:** the engine runs these tickets itself and the bootstrap harness is removed.

## <a id="d2"></a>📜 D2: Where the icons and this repository's words live

**Chosen:** read the engine's `document-icons` section, and map this repository's words to entry names in a JSON file · **Where:** [`.claude/scripts/bootstrap_harness/tickets/icons/icon_list.py:35-37`](../../../.claude/scripts/bootstrap_harness/tickets/icons/icon_list.py#L35-L37) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One list, plus aliases | REQ-T07-09 asks for one list; the alias file holds no icon, so no icon is stated twice | The harness reads a file of the engine |
| A list of the harness's own | No dependency on the engine | Two lists that drift, against D53 |
| Add every repository heading to the engine's list | No second file | The list the engine writes projects from would hold this repository's ticket review titles |

**Trade-off:** the harness breaks if the section moves, and it says so with its own exception. The one entry this ticket did add to the engine's list is `review`, approved by the person, in [`src/hscaffold/conf/app.yaml:7976-7979`](../../../src/hscaffold/conf/app.yaml#L7976-L7979): the alternative was to map review headings to an entry with another meaning, or to leave them reported.

**Revisit when:** the engine gains its own handling of a project's extra heading words.

## <a id="d3"></a>📜 D3: How pages written before keep passing

**Chosen:** headings are read by their words, and the old statuses and Events heading are still accepted · **Where:** [`.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py:75`](../../../.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py#L75) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Match by words, accept old values | D47 holds: open tickets were not restyled and still pass; an existing Events table keeps receiving its rows, in [`.claude/scripts/bootstrap_harness/reports/progress/events/events_log.py:103`](../../../.claude/scripts/bootstrap_harness/reports/progress/events/events_log.py#L103) | Two forms stay readable, see [`.claude/scripts/bootstrap_harness/tickets/ticket_checker.py:54-55`](../../../.claude/scripts/bootstrap_harness/tickets/ticket_checker.py#L54-L55) |
| Require the new headings | One form to read | Open tickets' documents would fail the checks in the middle of their work |

**Trade-off:** the readers ignore icons, so only the icon check notices a wrong one, and nothing runs it in the checks or in CI (a follow-up of the first review round, in [REVIEW.md](REVIEW.md)).

**Revisit when:** no open ticket holds the old form.

## <a id="d4"></a>📜 D4: How links survive a new icon

**Chosen:** add `<a id>` only where some page links to the words-only anchor · **Where:** [`.claude/scripts/bootstrap_harness/tickets/icons/page_restyler.py:152-158`](../../../.claude/scripts/bootstrap_harness/tickets/icons/page_restyler.py#L152-L158) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Tags only where linked | Fewer changed lines; criteria 2 and 3 hold for the links that exist | A link written later to a heading's words finds no anchor until the command runs again |
| A tag on every heading | Any future words-only link resolves | Markup on every heading with no reader |
| Rewrite the links to the new slugs | No tags | Changes link targets, which only icons and anchors may not do (D53) |

**Trade-off:** later links must use the new slug or run the restyle again. The engine's comparer had to learn to drop the tags, in [`src/hscaffold/module/document/heading/heading.py:45`](../../../src/hscaffold/module/document/heading/heading.py#L45): that was an approved plan change.

**Revisit when:** broken links to restyled headings appear.

## <a id="d5"></a>📜 D5: How review headings are matched

**Chosen:** each review title is an alias of its own · **Where:** [`.claude/skills/ticket/templates/document-icons.json:100-165`](../../../.claude/skills/ticket/templates/document-icons.json#L100-L165) · **Source:** approved plan changes, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ One alias per title | Fits the alias lookup, which compares whole words, in [`.claude/scripts/bootstrap_harness/tickets/icons/icon_list.py:122`](../../../.claude/scripts/bootstrap_harness/tickets/icons/icon_list.py#L122); the person approved review round titles as aliases | Each new confirm-fixes review needs a new alias before the check passes again; some aliases are not round titles |
| Match a review heading by a pattern (the reviewer's follow-up) | No alias per ticket and round | Needs a new kind of heading rule in the list reader and its tests |

**Trade-off:** upkeep of the alias file, left as a follow-up.

**Revisit when:** the next confirm-fixes review makes the check fail.

## <a id="d6"></a>📜 D6: What the check and the comparison judge

**Chosen:** a line is right when the restyler would leave it, and two texts are the same once icons and anchors are removed · **Where:** [`.claude/scripts/bootstrap_harness/tickets/icons/icon_check.py:79-103`](../../../.claude/scripts/bootstrap_harness/tickets/icons/icon_check.py#L79-L103) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Check through the restyler | The rule is written once, so check and restyle cannot disagree | A mistake in the restyler is not caught by the check |
| A second statement of the rule | An independent check | Two places to change for each new kind of line |

The comparison removes every icon of the list anywhere in a text, and also the fences and `&lt;` that the plan renderer adds, in [`.claude/scripts/bootstrap_harness/tickets/icons/icon_check.py:105-124`](../../../.claude/scripts/bootstrap_harness/tickets/icons/icon_check.py#L105-L124). The alternative is a strict comparison of icon positions only, which would report every plan view rendered again.

**Trade-off:** the comparison would not notice an icon of the list added or removed inside prose. The reviewer's first round named this as something to look at.

**Revisit when:** the comparison is used to guard changes other than this restyle.

## <a id="d7"></a>📜 D7: How an open ticket's plan stays up to date

**Chosen:** `plan.py check` compares headings and listed items by their words · **Where:** [`.claude/scripts/bootstrap_harness/plans/rendering/plan_page.py:90`](../../../.claude/scripts/bootstrap_harness/plans/rendering/plan_page.py#L90) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare without icons | Plans of running tickets stay valid without touching their files | A view with a wrong icon counts as up to date |
| Render every open plan again | One exact comparison | Writes files of other tickets (TKT-16) |

**Trade-off:** `plan.py check` no longer guards icons.

**Revisit when:** no open plan was rendered before the icons.

## <a id="d8"></a>📜 D8: The icon of "Note on the relayed request"

**Chosen:** the `review` entry · **Where:** [`.claude/skills/ticket/templates/document-icons.json:165`](../../../.claude/skills/ticket/templates/document-icons.json#L165) · **Source:** task FIX-K10+K17+K18+K19

| Option | For | Against |
| --- | --- | --- |
| ✅ The review entry | The heading passes the icon check and reads as part of the review | Not the suggested entry |
| The information entry, as suggested | Closer to the meaning of a note | The check fails on [`docs/tickets/T9.03/REVIEW.md`](../T9.03/REVIEW.md): U+2139 is of Unicode category `Ll` and is not recognised as an icon |
| Change the icon detection in [`.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py`](../../../.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py) | Would let the information icon be used | The file was outside the task's files |

**Trade-off:** the heading takes the review icon rather than the information one.

**Revisit when:** the icon detection accepts U+2139, see [`.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py:27`](../../../.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py#L27).

## <a id="d9"></a>📜 D9: Output of the restyle on three plans

**Chosen:** keep the command's output, including the change that makes `plan.py check` pass · **Where:** [`docs/tickets/T5.29/PLAN.md`](../T5.29/PLAN.md), [`docs/tickets/T7.11/PLAN.md`](../T7.11/PLAN.md), [`docs/tickets/T9.06/PLAN.md`](../T9.06/PLAN.md) and their progress pages · **Source:** task K24

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep the command's output | Only the command writes these pages, and `icons.py same` confirms that only icons and anchors changed | The task's "prints what it printed before" is not met for these three tickets |
| Undo the Specifications section changes by hand | The old failures stay as they were | Hand editing of restyled pages |
| Report the task as blocked on the difference | No judgement call by the worker | Holds the ticket for a difference that only removes failures |

**Trade-off:** the literal done-when of K24 is not met for three tickets.

**Revisit when:** a done-when compares check outputs again: it should allow failures that the restyle removes.

## 🧐 Assumptions behind the choices

- K24 (approved plan change, 2026-12-23 11:34): the tickets merged during the run are restyled by a task of their own, with K19's rules, since K19 was already integrated. This is accepted under TKT-11, because the person approved it: supports [D9](#d9).
- The restyled progress page of a done ticket keeps its status word 'Planned' and only takes 📋, accepted under REQ-T07-09 criterion 2: supports [D3](#d3).
