from __future__ import annotations

# Standard library imports
from pathlib import Path
from shutil import copyfile
from typing import List, Sequence, Tuple

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.board.babysit.push.push import RoundPush
from tests.e2e.board.babysit.fake.host import RecordingHost


class BarePush(RoundPush):
    """A push whose commit is a real one on the ticket's branch of the bare remote, made with no done check.

    The lease of ``push`` stays the real one. The commit holds only the given paths, taken from the project root,
    and is made in a temporary worktree of the remote head, so the root's checkout does not change.
    """

    def __init__(self, root: Path, host: RecordingHost) -> None:
        super().__init__(root, host)
        self.project = root
        self.stand_in = host
        self.process = GitProcess()
        self.commits: List[Tuple[str, str, List[str]]] = []

    async def commit_and_push(self, ticket_id: str, subject: str, paths: Sequence[str]) -> str:
        branch = f"feature/{ticket_id}"
        folder = self.project.parent / f"push-{ticket_id}"
        await self.process.call(["fetch", "-q", "origin"], self.project)
        await self.process.call(["worktree", "add", "-q", "--detach", str(folder), f"origin/{branch}"], self.project)
        for name in paths:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            copyfile(self.project / name, folder / name)
        await self.process.call(["add", "--", *paths], folder)
        await self.process.call(["commit", "-q", "-m", f"{ticket_id}: {subject}"], folder)
        sha = (await self.process.call(["rev-parse", "HEAD"], folder)).strip()
        await self.process.call(["push", "-q", "origin", f"HEAD:{branch}"], folder)
        await self.process.call(["worktree", "remove", "--force", str(folder)], self.project)
        for number, pull in list(self.stand_in.pulls.items()):
            if pull.head == branch:
                self.stand_in.pulls[number] = pull.model_copy(update={"head_commit": sha})
        self.commits.append((ticket_id, sha, sorted(paths)))
        return sha
