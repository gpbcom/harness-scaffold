from __future__ import annotations

# Standard library imports
from typing import NamedTuple


class MeasuredStep(NamedTuple):
    """What one step of a contender measured on one sample.

    Attributes:
        contender (str): The contender that ran the step.
        sample (str): The sample project the step ran on.
        step (str): The step of the catalogue.
        exit_code (int): The exit code of the command, 124 on a timeout and 127 for a program that is not found.
        time_s (float): How long the command ran, in seconds.
        input_tokens (int): The input tokens of the agent's calls, 0 for a ``command`` step.
        output_tokens (int): The output tokens of the agent's calls, 0 for a ``command`` step.
        cost_usd (float): The cost of the agent's calls in USD, 0 for a ``command`` step.
        interventions (int): The person's answers or approvals the command stands for.
        output (str): The standard output then the standard error of the command.
    """

    contender: str
    sample: str
    step: str
    exit_code: int
    time_s: float
    input_tokens: int
    output_tokens: int
    cost_usd: float
    interventions: int
    output: str
