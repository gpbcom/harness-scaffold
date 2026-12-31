from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List, Optional, Sequence

# Third-party imports
import pytest
from pydantic import BaseModel

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnauthorizedError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


class TestGitLabSecrecy:
    def _json(self, answer: Optional[BaseModel]) -> str:
        return answer.model_dump_json() if answer is not None else "null"

    def test_the_token_is_in_no_answer_no_log_record_and_no_error_and_travels_only_in_the_header(
        self,
        gitlab_config: GitConfig,
        recorded_gitlab: RecordedGitLab,
        gitlab_token: str,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        person = GitLabAdapter(gitlab_config, GitCaller.PERSON)
        agent = GitLabAdapter(gitlab_config, GitCaller.AGENT)
        answers: Sequence[Optional[BaseModel]] = [
            asyncio.run(person.check_access()),
            asyncio.run(person.current_account()),
            asyncio.run(person.open_pull_request("feature", "main", "title", "body")),
            asyncio.run(person.enable_automerge(1)),
            asyncio.run(person.merge_pull_request(1)),
            asyncio.run(person.set_branch_protection("feature", BranchProtection(branch="feature"))),
            asyncio.run(person.start_workflow("ci", "feature", {})),
            asyncio.run(person.create_release("v1", "notes")),
        ]
        texts: List[str] = [self._json(answer) for answer in answers]
        with pytest.raises(SEGitHostError) as reserved:
            asyncio.run(agent.merge_pull_request(1))
        with pytest.raises(SEGitHostUnauthorizedError) as refused:
            asyncio.run(person.find_account("stranger"))
        texts.extend([str(reserved.value), str(refused.value)])

        assert recorded_gitlab.unmatched == []
        assert gitlab_token not in "\n".join(texts)
        assert all(gitlab_token not in record.getMessage() for record in caplog.records)
        assert recorded_gitlab.tokens
        assert all(token == gitlab_token for token in recorded_gitlab.tokens)
