from __future__ import annotations

# Standard library imports
import re
import time
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple, cast

# First-party imports
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.github.board.board_printer import BoardPrinter
from bootstrap_harness.github.board.dependents.dependent_moves import DependentMoves
from bootstrap_harness.github.board.gateway.github_client import GithubClient
from bootstrap_harness.github.board.roadmap.board_roadmap import BoardRoadmap
from bootstrap_harness.github.board.roadmap.issue_bodies import IssueBodies
from bootstrap_harness.github.board.state.board_state import BoardState
from bootstrap_harness.github.board.statuses.board_statuses import BoardStatuses
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.roadmap.roadmap_graph import RoadmapGraph
from bootstrap_harness.reports.gantt.roadmap.roadmap_pages import RoadmapPages
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText
from bootstrap_harness.tickets.group.done_tickets import DoneTickets
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class Board:
    """The roadmap, its ticket graph, the merged tickets, and their mirror on GitHub.

    Attributes:
        dry_run (bool): Whether to only say what would be done, writing nothing on GitHub or on disk.
        config (BoardConfig): Where the board lives.
        client (GithubClient): The calls to GitHub.
        printer (BoardPrinter): What the person is told while the board works.
        state (BoardState): What exists on GitHub, and each card's column.
        graph (JsonTypes.Object): The ticket graph.
        phases (List[Dict[str, str]]): The phases of the roadmap.
        epics (List[Dict[str, str]]): The epics of the roadmap.
        tickets (List[Dict[str, str]]): The tickets of the roadmap.
        by_id (Dict[str, Dict[str, str]]): The tickets by ID.
        done (Set[str]): The tickets that are done.
        finished (Set[str]): The tickets whose pull request is open or merged.
        open (Set[str]): The tickets with a run that is open.
        critical (List[str]): The tickets of the critical path.
        pages (RoadmapPages): The phase pages.
        text (TicketText): The reading of tickets and cells.
        bodies (IssueBodies): The title, body and labels of every issue.
        judge (BoardStatuses): The column of every card.
        dependents (DependentMoves): The extra moves that a move to Done brings to the tickets that waited on it.
        logger (Logger): Logger instance.

    Notes:
        - **Every call to GitHub is recorded in the state as soon as it is made**, so that a stop (GitHub throttles
          content creation) is resumed by running the command again (TKT-23).
        - Moving a card never changes a tracked file: the columns are a local cache (TKT-17).
        - A move to Done also moves to Ready the tickets it unblocked, paced by ``HS_BOARD_PAUSE_S``, and a write
          that GitHub refuses is kept pending, in the local cache, until ``sync`` or the next move makes it.
    """

    def __init__(
        self,
        dry_run: bool = False,
        config: Optional[BoardConfig] = None,
        client: Optional[GithubClient] = None,
        printer: Optional[BoardPrinter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Read the board's state, the ticket graph, the roadmap and the tickets' states.

        Args:
            dry_run (bool): Whether to only say what would be done, writing nothing on GitHub or on disk.
            config (Optional[BoardConfig]): Where the board lives. Defaults to the environment's repository.
            client (Optional[GithubClient]): The calls to GitHub.
            printer (Optional[BoardPrinter]): What the person is told while the board works.
            logger (Optional[Logger]): Logger instance.

        Raises:
            SystemExit: When the ticket graph and the phase pages do not list the same tickets.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.dry_run = dry_run
        self.config = config if config else BoardConfig()
        self.printer = printer if printer else BoardPrinter()
        self.client = client if client else GithubClient(self.config, self.printer)
        self.state = BoardState(self.config)
        self.pages = RoadmapPages(self.config.paths)
        self.text = TicketText()
        self.graph = RoadmapGraph(self.config.paths, self.pages).load()
        roadmap = BoardRoadmap(self.config, self.pages, self.text)
        self.phases, self.epics, self.tickets = roadmap.read()
        done_tickets = DoneTickets()
        self.done = set(done_tickets.done_tickets(self.config.main))
        self.finished = done_tickets.ledger.finished_tickets(
            self.config.main, done_tickets.ledger.develop_ref(self.config.main)
        )
        self.open = set(TicketStates().open_states(self.config.main))
        self.by_id = {t["id"]: t for t in self.tickets}
        graph_tickets = cast(JsonTypes.Object, self.graph["tickets"])
        differ = sorted(set(self.by_id) ^ set(graph_tickets), key=self.text.key)
        if differ:
            self.logger.error("The ticket graph and the phase pages differ on %d tickets.", len(differ))
            raise SystemExit(f"ticket-graph.json and the phase pages differ on: {', '.join(differ)}")
        self.critical = self._critical_path()
        external = {
            item[0]: item
            for items in cast(Dict[str, List[List[str]]], self.graph.get("external_items", {})).values()
            for item in items
        }
        self.external = external
        self.bodies = IssueBodies(
            self.config, roadmap, self.graph, self.phases, self.epics, self.tickets, self.critical
        )
        self.judge = BoardStatuses(
            self.config, self.graph, self.phases, self.epics, self.tickets, self.done, self.finished, self.open
        )
        self.dependents = DependentMoves(self.graph, self.tickets)

    ############################
    # Internal Helpers Methods #
    ############################

    def _critical_path(self) -> List[str]:
        """Return the tickets of the critical path, read from the generated parallel plan.

        Returns:
            List[str]: The ticket IDs, empty when the plan does not exist or names none.
        """
        html = self.config.roadmap / "gantt" / "parallel-plan.html"
        match = re.search(r'"crit":\[([^\]]*)\]', html.read_text(encoding="utf-8")) if html.is_file() else None
        critical = re.findall(r"T\d+\.\d+", match.group(1)) if match else []
        self.logger.debug("The critical path holds %d tickets.", len(critical))
        return critical

    def _step(self, message: str) -> None:
        """Say one step done and, unless in a dry run, save the state and pause before the next call.

        Args:
            message (str): What was done.

        Notes:
            Saving after each step lets a stopped bootstrap resume where it stopped, and the pause keeps GitHub from
            throttling the calls.
        """
        self.printer.out(message)
        if not self.dry_run:
            self.state.save()
            self.logger.debug("Saved the state and paused for %s s.", self.config.pause_s)
            time.sleep(self.config.pause_s)

    def _write_cache(self, statuses: Dict[str, str]) -> None:
        """Write the local cache of the board that the status line reads.

        Args:
            statuses (Dict[str, str]): The column of each phase, epic and ticket.
        """
        self.state.write_cache(statuses, {t["id"]: t["title"] for t in self.tickets})

    def _follow(self, moves: List[Tuple[str, str]]) -> None:
        """Make extra card moves, one after the other, and keep pending those that GitHub refuses.

        Args:
            moves (List[Tuple[str, str]]): The card and the key of its new column, in order.

        Notes:
            - ``_set_status`` pauses ``HS_BOARD_PAUSE_S`` after each move, which spaces the writes.
            - On the first refused write, that move and every move left are kept pending and no other write is tried.
        """
        for index, (ident, column) in enumerate(moves):
            if ident not in self.state.issues:
                continue
            try:
                self._set_status(ident, column)
            except SystemExit:
                left = [(i, c) for i, c in moves[index:] if i in self.state.issues]
                for kept, kept_column in left:
                    self.state.pending[kept] = kept_column
                self.state.save()
                self.logger.warning("GitHub refused a card move, so %d card moves are kept pending.", len(left))
                self.printer.out(f"⏸️  {len(left)} card moves kept pending: board.py sync or the next move makes them")
                return
            self.state.pending.pop(ident, None)
        self.state.save()

    def _labels(self) -> None:
        """Create the labels of the roadmap the repository lacks, one ``phase:P<n>`` label per phase included."""
        wanted = dict(self.config.LABELS)
        for phase in self.phases:
            number = int(phase["number"])
            wanted[f"phase:P{number}"] = (
                self.pages.phase_colour(number)[0],
                f"Phase P{number} of the roadmap: {phase['name']}",
            )
        if self.dry_run:
            self.logger.debug("A dry run lists %d labels.", len(wanted))
            self.printer.out(f"🏷️  {len(wanted)} labels")
            return
        listed = cast(
            List[Dict[str, str]],
            self.client.gh(["label", "list", "-R", self.config.repo, "--limit", "200", "--json", "name"]),
        )
        existing = {label["name"] for label in listed}
        for name, (colour, description) in wanted.items():
            if name not in existing and not self.dry_run:
                self.client.gh(
                    [
                        "label",
                        "create",
                        name,
                        "-R",
                        self.config.repo,
                        "--color",
                        colour,
                        "--description",
                        description,
                    ]
                )
                self.logger.info("Created the label %s.", name)
                self._step(f"🏷️  label {name}")

    def _milestones(self) -> None:
        """Create one milestone per phase that has none yet, due on the phase's last day."""
        for phase in self.phases:
            if phase["id"] in self.state.milestones:
                continue
            title = f"{phase['id']}: {phase['name']}"
            if self.dry_run:
                self.printer.out(f"🏆 milestone {title}")
                continue
            payload: JsonTypes.Object = {"title": title, "description": phase["note"][:500]}
            if phase["end"]:
                payload["due_on"] = f"{phase['end']}T23:59:59Z"
            created = cast(Dict[str, int], self.client.rest("POST", f"repos/{self.config.repo}/milestones", payload))
            self.state.milestones[phase["id"]] = created["number"]
            self._step(f"🏆 milestone {title}")

    def _project(self) -> None:
        """Create the project of the board, link it to the repository and set the options of its Status field.

        Notes:
            It does nothing in a dry run, or when the state already records a project, so that a resumed bootstrap
            never makes a second one.
        """
        if self.state.has_project() or self.dry_run:
            self.logger.debug("The project is not created: it exists or this is a dry run.")
            return
        config, gql = self.config, self.client.gql
        owner = gql(f"query($login:String!){{ {config.owner_field}(login:$login){{ id }} }}", login=config.owner)[
            config.owner_field
        ]["id"]  # type: ignore[index]
        project = gql(
            "mutation($o:ID!,$t:String!){ createProjectV2(input:{ownerId:$o,title:$t}){ projectV2{ id number url } } }",
            o=owner,
            t=config.project_title,
        )["createProjectV2"]["projectV2"]  # type: ignore[index]
        repo_id = gql(
            "query($o:String!,$n:String!){ repository(owner:$o,name:$n){ id } }", o=config.owner, n=config.name
        )["repository"]["id"]  # type: ignore[index]
        gql(
            "mutation($p:ID!,$r:ID!){ linkProjectV2ToRepository(input:{projectId:$p,repositoryId:$r}){ "
            "clientMutationId } }",
            p=project["id"],
            r=repo_id,
        )
        field = gql(
            """query($p:ID!){ node(id:$p){ ... on ProjectV2 { field(name:"Status"){ ... on ProjectV2SingleSelectField {
                    id options{ id name } } } } } }""",
            p=project["id"],
        )["node"]["field"]  # type: ignore[index]
        by_key = {
            config.DEFAULT_OPTIONS[o["name"]]: o["id"] for o in field["options"] if o["name"] in config.DEFAULT_OPTIONS
        }
        options = [
            {"name": name, "color": colour, "description": text, **({"id": by_key[k]} if k in by_key else {})}
            for k, name, colour, text in config.STATUSES
        ]
        updated = gql(
            """mutation($f:ID!,$o:[ProjectV2SingleSelectFieldOptionInput!]){ updateProjectV2Field(input:{fieldId:$f,
                      singleSelectOptions:$o}){ projectV2Field{ ... on ProjectV2SingleSelectField { options{ id name } } } } }""",  # noqa: E501
            f=field["id"],
            o=options,
        )["updateProjectV2Field"]["projectV2Field"]["options"]  # type: ignore[index]
        names = {name: k for k, name, _, _ in config.STATUSES}
        self.state.data["project"] = {
            "id": project["id"],
            "number": project["number"],
            "url": project["url"],
            "status_field": field["id"],
            "status": {names[o["name"]]: o["id"] for o in updated},
        }
        for name, layout, query in config.VIEWS:
            view = gql(
                "mutation($p:ID!,$n:String!,$l:ProjectV2ViewLayout!){ createProjectV2View(input:{projectId:$p,name:$n,"
                "layout:$l}){ projectV2View{ id } } }",
                p=project["id"],
                n=name,
                l=layout,
            )
            if query:
                gql(
                    "mutation($v:ID!,$f:String!){ updateProjectV2View(input:{viewId:$v,filter:$f}){ "
                    "clientMutationId } }",
                    v=view["createProjectV2View"]["projectV2View"]["id"],  # type: ignore[index]
                    f=query,
                )
        self.logger.info("Created the project of the board.")
        self._step(f"🗂️  project {project['url']}")

    def _create_issue(self, ident: str, title: str, body: str, labels: List[str], phase: str) -> None:
        """Create the issue of one phase, epic or ticket, unless the state already records it.

        Args:
            ident (str): The ID of the phase, epic or ticket.
            title (str): The issue's title.
            body (str): The issue's body.
            labels (List[str]): The issue's labels.
            phase (str): The phase whose milestone the issue goes in.
        """
        if ident in self.state.issues:
            self.logger.debug("The issue of %s exists already.", ident)
            return
        if self.dry_run:
            self.logger.debug("A dry run does not create the issue of %s.", ident)
            self.printer.out(f"📝 issue {title}")
            return
        payload = {"title": title, "body": body, "labels": labels, "milestone": self.state.milestones[phase]}
        created = cast(JsonTypes.Object, self.client.rest("POST", f"repos/{self.config.repo}/issues", payload))
        self.state.issues[ident] = {"number": created["number"], "node": created["node_id"], "db": created["id"]}
        self.logger.info("Created the issue %s for %s.", created["number"], ident)
        self._step(f"📝 #{created['number']} {title}")

    def _issues(self) -> None:
        """Create the issue of every phase, epic and ticket of the roadmap that has none yet."""
        phase_of = {e["id"]: e["phase"] for e in self.epics} | {t["id"]: t["phase"] for t in self.tickets}
        self.logger.debug("Creating the issues of the roadmap that have none yet.")
        for ident, (title, body, labels) in self.bodies.expected_issues().items():
            self._create_issue(ident, title, body, labels, phase_of.get(ident, ident))

    def _github_issues(self) -> Dict[int, JsonTypes.Object]:
        """Return every issue of the repository as GitHub holds it, by number (pull requests left out).

        Returns:
            Dict[int, JsonTypes.Object]: The issues.
        """
        found: Dict[int, JsonTypes.Object] = {}
        page = 1
        while True:
            batch = self.client.rest("GET", f"repos/{self.config.repo}/issues?state=all&per_page=100&page={page}") or []
            assert isinstance(batch, list)
            for issue in batch:
                if isinstance(issue, dict) and "pull_request" not in issue:
                    found[int(issue["number"])] = issue
            if len(batch) < 100:
                self.logger.debug("Read %d issues of GitHub.", len(found))
                return found
            page += 1

    def _links(self) -> None:
        """Link each epic to its phase and each ticket to its epic as sub-issues, and each prerequisite as Blocked by.

        Notes:
            Each link made is recorded in the state, and an answer saying the link exists counts as made, so that the
            command can run again (TKT-23).
        """
        graph_tickets = cast(Dict[str, Dict[str, List[str]]], self.graph["tickets"])
        issues = self.state.issues
        pairs = [(e["phase"], e["id"]) for e in self.epics] + [(t["epic"], t["id"]) for t in self.tickets if t["epic"]]
        for parent, child in pairs:
            if [parent, child] in self.state.subissues or self.dry_run:
                continue
            self.client.gql(
                "mutation($i:ID!,$s:ID!){ addSubIssue(input:{issueId:$i,subIssueId:$s}){ clientMutationId } }",
                tolerate_existing=True,
                i=issues[parent]["node"],
                s=issues[child]["node"],
            )
            self.state.subissues.append([parent, child])
            self.logger.info("Linked %s as a sub-issue of %s.", child, parent)
            self._step(f"🌳 {parent} › {child}")
        for ticket in self.bodies.ticket_order():
            for dep in graph_tickets[ticket["id"]]["deps"]:
                if [ticket["id"], dep] in self.state.blocked or self.dry_run:
                    continue
                self.client.gql(
                    "mutation($i:ID!,$b:ID!){ addBlockedBy(input:{issueId:$i,blockingIssueId:$b}){ "
                    "clientMutationId } }",
                    tolerate_existing=True,
                    i=issues[ticket["id"]]["node"],
                    b=issues[dep]["node"],
                )
                self.state.blocked.append([ticket["id"], dep])
                self.logger.info("Marked %s as blocked by %s.", ticket["id"], dep)
                self._step(f"⛓️  {ticket['id']} blocked by {dep}")

    def _set_status(self, ident: str, status: str) -> None:
        """Put an issue's card on the board, when it is not yet, and move it to a column.

        Args:
            ident (str): The ID of the phase, epic or ticket.
            status (str): The key of the column.
        """
        project = self.state.project
        items = self.state.items
        item = items.get(ident, {})
        if not item.get("id"):
            added = self.client.gql(
                "mutation($p:ID!,$c:ID!){ addProjectV2ItemById(input:{projectId:$p,contentId:$c}){ item{ id } } }",
                p=project["id"],
                c=self.state.issues[ident]["node"],
            )
            item = {"id": added["addProjectV2ItemById"]["item"]["id"]}  # type: ignore[index]
        if item.get("status") != status:
            self.client.gql(
                """mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){ updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,
                fieldId:$f,value:{singleSelectOptionId:$o}}){ clientMutationId } }""",  # noqa: E501
                p=project["id"],
                i=item["id"],
                f=project["status_field"],
                o=project["status"][status],  # type: ignore[index]
            )
            item["status"] = status
        items[ident] = item
        self.logger.info("Moved the card of %s to %s.", ident, status)
        self._step(f"{self.config.ICON[status]} {ident} → {status}")

    def _close(self, ident: str, done: bool) -> None:
        """Close an issue once, when its work is done.

        Args:
            ident (str): The ID of the phase, epic or ticket.
            done (bool): Whether its work is done.
        """
        if done and ident not in self.state.closed:
            self.client.rest(
                "PATCH",
                f"repos/{self.config.repo}/issues/{self.state.issues[ident]['number']}",
                {"state": "closed", "state_reason": "completed"},
                tolerate_existing=True,
            )
            self.state.closed.append(ident)
            self._step(f"🏁 closed {ident}")

    def _close_milestone(self, phase: str) -> None:
        """Close the milestone of a phase that is done, once: GitHub never closes a milestone by itself (TKT-17).

        Args:
            phase (str): The ID of the phase.
        """
        number = self.state.milestones.get(phase)
        marker = f"milestone:{phase}"
        if number is None or marker in self.state.closed:
            self.logger.debug("The milestone of %s is not to close.", phase)
            return
        self.client.rest(
            "PATCH", f"repos/{self.config.repo}/milestones/{number}", {"state": "closed"}, tolerate_existing=True
        )
        self.state.closed.append(marker)
        self.logger.info("Closed the milestone of %s.", phase)
        self._step(f"🏆 closed the milestone of {phase}")

    def _record_placed(self) -> None:
        """Record the done tickets every card now follows, so that no other sync is due until the next merge (L-93)."""
        done = sorted(self.done, key=self.text.key)
        if done != self.state.placed:
            self.state.placed[:] = done
            self.state.save()
        self.logger.debug("The cards follow %d done tickets.", len(done))

    def _held(self, statuses: Dict[str, str]) -> Dict[str, str]:
        """Return the column each card really has on GitHub, or its computed one when it was never moved.

        Args:
            statuses (Dict[str, str]): The computed column of each card.

        Returns:
            Dict[str, str]: The column of each card.

        Notes:
            A move changes a few cards only: the others keep the column GitHub shows, so that ``board.py show`` and the
            status line never show a card where it is not (L-93).
        """
        if not self.state.has_project():
            self.logger.debug("The board has no project: the computed columns are kept.")
            return statuses
        moved = {ident: item["status"] for ident, item in self.state.items.items() if "status" in item}
        return statuses | {ident: column for ident, column in moved.items() if ident in statuses}

    ############################
    # Publicly Exposed Methods #
    ############################

    def expected_issues(self) -> Dict[str, Tuple[str, str, List[str]]]:
        """Return the title, body and roadmap labels of every issue, phases first, tickets in prerequisite order.

        Returns:
            Dict[str, Tuple[str, str, List[str]]]: The title, body and labels of each issue, by ID.
        """
        return self.bodies.expected_issues()

    def refresh(self) -> None:
        """Bring GitHub in line with the roadmap after the specifications changed (TKT-17).

        Notes:
            New phases, epics, tickets, sub-issues and prerequisites are created as ``bootstrap`` does; then every issue
            whose title, body or roadmap labels differ from the pages is updated (labels a person added are kept), and
            every milestone takes its phase's end date. The columns are recomputed last.
        """
        repo = self.config.repo
        self._labels()
        self._milestones()
        self._issues()
        self._links()
        current = {} if not self.state.issues else self._github_issues()
        managed = {"type:phase", "type:epic", "type:ticket", "critical-path", "field"}
        stale = 0
        for ident, (title, body, labels) in self.bodies.expected_issues().items():
            number = self.state.issues.get(ident, {}).get("number")
            issue = current.get(int(cast(int, number))) if number else None
            if issue is None:
                self.logger.warning("The issue of %s is not on GitHub.", ident)
                continue
            names = {str(label["name"]) for label in cast(List[JsonTypes.Object], issue.get("labels", []))}
            roadmap = {n for n in names if n in managed or n.startswith(("phase:", "size:"))}
            same = issue.get("title") == title and str(issue.get("body") or "").strip() == body.strip()
            if same and roadmap == set(labels):
                continue
            stale += 1
            if self.dry_run:
                self.printer.out(f"✏️  would update #{number} {ident}")
                continue
            payload: JsonTypes.Object = {
                "title": title,
                "body": body,
                "labels": sorted((names - roadmap) | set(labels)),
            }
            self.client.rest("PATCH", f"repos/{repo}/issues/{number}", payload)
            self._step(f"✏️  #{number} {ident} updated")
        self.logger.info("Found %d issues to update.", stale)
        self.printer.out(f"{stale} issues to update" if self.dry_run else f"{stale} issues updated")
        for phase in self.phases:
            milestone = self.state.milestones.get(phase["id"])
            if milestone and phase["end"] and not self.dry_run:
                self.client.rest(
                    "PATCH",
                    f"repos/{repo}/milestones/{milestone}",
                    {
                        "title": f"{phase['id']}: {phase['name']}",
                        "description": phase["note"][:500],
                        "due_on": f"{phase['end']}T23:59:59Z",
                    },
                )
        if not self.dry_run:
            self.place()
        self.logger.info("Refreshed the board of %s.", repo)

    def place(self) -> None:
        """Move every card to the column the repository gives it, close what is done and write the local cache.

        Notes:
            The done tickets are recorded last, once every card is placed: a sync cut off half-way is still due.
        """
        statuses = self.judge.statuses()
        for ident, status in statuses.items():
            if self.dry_run:
                continue
            if self.state.items.get(ident, {}).get("status") != status:
                self._set_status(ident, status)
            self._close(ident, status == "done")
        if not self.dry_run:
            for phase in self.phases:
                if statuses.get(phase["id"]) == "done":
                    self._close_milestone(phase["id"])
            if self.state.pending:
                self.state.pending.clear()
                self.state.save()
            self._record_placed()
        self._write_cache(statuses)
        self.logger.info("Placed %d cards.", len(statuses))

    def bootstrap(self) -> None:
        """Create, or complete after a stop, the labels, milestones, project, issues, links and columns of the board."""
        self._labels()
        self._milestones()
        self._project()
        self._issues()
        self._links()
        self.place()
        if self.dry_run:
            graph_tickets = cast(Dict[str, Dict[str, List[str]]], self.graph["tickets"])
            deps = sum(len(v["deps"]) for v in graph_tickets.values())
            self.printer.out(
                f"{len(self.phases)} phases, {len(self.epics)} epics, {len(self.tickets)} tickets, {deps} blocked-by"
            )
        else:
            self.printer.out(f"✅ Board ready: {self.state.project['url']}")
        self.logger.info("Bootstrapped the board of %s.", self.config.repo)

    def move(self, ticket: str, status: str) -> None:
        """Move a ticket's card, its epic's, its phase's and the unblocked tickets', then write the local cache.

        Args:
            ticket (str): The ticket ID.
            status (str): The key of the ticket's new column.

        Raises:
            SystemExit: When GitHub refuses the ticket's own move, which is then kept pending.

        Notes:
            - A move to Done also moves to Ready each ticket it unblocked, paced, with refused writes kept pending.
            - A move that blocks nothing makes exactly the calls it made before.
        """
        columns = {ident: item["status"] for ident, item in self.state.items.items() if "status" in item}
        statuses = self.judge.statuses()
        statuses[ticket] = status
        if "project" in self.state.data and ticket in self.state.issues:
            try:
                self._set_status(ticket, status)
            except SystemExit:
                self.state.pending[ticket] = status
                self.state.save()
                self.logger.error("GitHub refused the move of %s to %s, which is kept pending.", ticket, status)
                raise
            epic = self.by_id[ticket]["epic"]
            parents = [parent for parent in (epic, self.by_id[ticket]["phase"]) if parent]
            for parent in parents:
                self._set_status(parent, statuses[parent])
            for ident in [ticket, *parents]:
                self.state.pending.pop(ident, None)
            self._follow(list(self.state.pending.items()))
            if status == "done" and self.dependents.dependents(ticket):
                self.done.add(ticket)
                after = self.judge.statuses()
                after[ticket] = status
                moves = self.dependents.moves(ticket, status, after, columns)
                self._follow(moves)
                for ident, column in moves:
                    statuses[ident] = column
        self._write_cache(self._held(statuses))
        name = {k: n for k, n, _, _ in self.config.STATUSES}[status]
        self.logger.info("Moved %s to %s.", ticket, status)
        self.printer.out(f"{self.config.ICON[status]} {ticket} → {name}")
