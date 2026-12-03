from __future__ import annotations

from typing import ClassVar, List

import pytest

from tests.harness.guard_role.helpers import APPROVAL_LABEL, ROLE_NAMES, bash, denied


class TestGuardRoleNeverMerge:
    REFUSED: ClassVar[List[str]] = [
        "gh pr merge 12",
        "gh pr merge 12 --auto --merge",
        "git merge feature/x",
        "git -C /tmp/w merge feature/x",
        "gh pr ready 12",
        "gh project item-edit --id I --project-id P --field-id F --single-select-option-id O",
        f"gh issue edit 12 --remove-label {APPROVAL_LABEL}",
        f'gh pr edit 12 --remove-label "{APPROVAL_LABEL}"',
        f"gh issue edit 12 --remove-label bug,{APPROVAL_LABEL}",
        f"gh label delete {APPROVAL_LABEL} --yes",
        f"gh api -X DELETE repos/o/r/issues/12/labels/{APPROVAL_LABEL}",
        "kubectl apply -f app.yaml",
        "helm upgrade --install app chart",
        "terraform apply -auto-approve",
        "gh workflow run deploy.yml",
        "gh release create v1.0.0",
        "echo ok && gh pr merge 12",
        "gh api -X PUT repos/o/r/pulls/12/merge",
        "gh api repos/o/r/pulls/12/merge --method PUT",
        "gh api graphql -f query='mutation { mergePullRequest(input: {}) { clientMutationId } }'",
        "gh api graphql -f query='mutation { markPullRequestReadyForReview(input: {}) { clientMutationId } }'",
        "gh api graphql -f query='mutation { enablePullRequestAutoMerge(input: {}) { clientMutationId } }'",
        "gh pr create --title t --body b",
        "env gh pr merge 12",
        "env FOO=1 gh pr merge 12",
        "command gh pr merge 12",
        "timeout 60 gh pr merge 12",
        "nohup gh pr merge 12",
        "nice -n 5 gh pr merge 12",
        "xargs gh pr merge",
        'eval "gh pr merge 12"',
    ]

    @pytest.mark.parametrize("role", ROLE_NAMES)
    @pytest.mark.parametrize("command", REFUSED)
    def test_no_role_merges_readies_unlabels_or_deploys(self, role: str, command: str) -> None:
        decision = bash(command, role=role)
        assert denied(decision)
        assert "BR-F25-05" in str(decision["permissionDecisionReason"])

    @pytest.mark.parametrize("agent_type", ["integrator", "implementer"])
    @pytest.mark.parametrize("command", REFUSED)
    def test_an_agent_type_without_a_role_variable_is_refused_too(self, agent_type: str, command: str) -> None:
        decision = bash(command, agent_type=agent_type)
        assert denied(decision)
        assert "BR-F25-05" in str(decision["permissionDecisionReason"])

    @pytest.mark.parametrize(
        "command",
        [
            "gh pr edit 12 --remove-label bug",
            "terraform validate",
            "helm lint chart",
            "kubectl get pods",
            "gh pr create --draft --title t --body b",
            "gh api repos/o/r/pulls/12",
        ],
    )
    def test_harmless_commands_of_the_backend_engineer_are_not_refused(self, command: str) -> None:
        assert not denied(bash(command, role="Backend Engineer"))

    def test_local_mode_leaves_the_commands_alone(self) -> None:
        assert bash("gh pr ready 12", role="Backend Engineer", ci=False) == {}
