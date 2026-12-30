from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.engine.orchestrator.run.agent.call.usage.usage import CallUsageMeter
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.catalog.entry.entry import ModelEntry
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog

FAST = "model-fast"
DEEP = "model-deep"
FAST_PRICE = 0.000002
DEEP_PRICE = 0.00001


def a_catalog(prices: Dict[str, Tuple[Optional[float], Optional[float]]]) -> ProviderCatalog:
    first = next(iter(prices))
    return ProviderCatalog(
        provider="anthropic",
        version="1",
        tiers={AgentTier.STRONG: first, AgentTier.MID: first, AgentTier.LIGHT: first},
        models=[
            ModelEntry(name=name, input_usd_per_token=read, output_usd_per_token=written)
            for name, (read, written) in prices.items()
        ],
    )


def equal_prices() -> ProviderCatalog:
    return a_catalog({FAST: (FAST_PRICE, FAST_PRICE), DEEP: (DEEP_PRICE, DEEP_PRICE)})


def a_meter(outputs: List[AgentOutput], catalog: Optional[ProviderCatalog] = None) -> CallUsageMeter:
    meter = CallUsageMeter(catalog)
    for output in outputs:
        meter.add(output)
    return meter


class TestCallUsageMeter:
    def test_a_call_with_no_output_has_neither_tokens_nor_cost(self) -> None:
        usage = a_meter([], equal_prices()).usage()

        assert usage.tokens is None
        assert usage.cost is None

    def test_the_tokens_of_two_attempts_are_summed_per_model(self) -> None:
        outputs = [AgentOutput(tokens={FAST: 100, DEEP: 7}), AgentOutput(tokens={FAST: 20})]

        assert a_meter(outputs).usage().tokens == {FAST: 120, DEEP: 7}

    def test_an_output_added_once_counts_once_however_often_the_usage_is_read(self) -> None:
        meter = a_meter([AgentOutput(tokens={FAST: 100})], equal_prices())

        first = meter.usage()
        second = meter.usage()

        assert first.tokens == {FAST: 100}
        assert second == first

    def test_two_attempts_with_equal_outputs_are_both_counted(self) -> None:
        outputs = [AgentOutput(tokens={FAST: 100}), AgentOutput(tokens={FAST: 100})]

        assert a_meter(outputs).usage().tokens == {FAST: 200}

    def test_outputs_without_tokens_give_no_tokens_and_no_cost(self) -> None:
        usage = a_meter([AgentOutput(), AgentOutput()], equal_prices()).usage()

        assert usage.tokens is None
        assert usage.cost is None

    def test_only_the_outputs_that_report_tokens_are_summed(self) -> None:
        outputs = [AgentOutput(), AgentOutput(tokens={FAST: 30})]

        assert a_meter(outputs).usage().tokens == {FAST: 30}

    @pytest.mark.parametrize("catalog", [None, equal_prices()], ids=["no-catalogue", "catalogue"])
    def test_the_costs_the_tool_reports_are_summed_before_any_price(self, catalog: Optional[ProviderCatalog]) -> None:
        outputs = [
            AgentOutput(tokens={FAST: 1000}, cost_usd=0.25),
            AgentOutput(tokens={FAST: 1000}, cost_usd=0.5),
        ]

        assert a_meter(outputs, catalog).usage().cost == pytest.approx(0.75)

    def test_reported_costs_are_summed_even_when_no_tokens_are_known(self) -> None:
        usage = a_meter([AgentOutput(cost_usd=0.1), AgentOutput(cost_usd=0.2)]).usage()

        assert usage.tokens is None
        assert usage.cost == pytest.approx(0.3)

    @pytest.mark.parametrize(
        "costs",
        [[None, None], [0.25, None], [None, 0.25]],
        ids=["none-reported", "first-only", "second-only"],
    )
    def test_a_missing_reported_cost_falls_back_to_the_catalogue_prices(self, costs: List[Optional[float]]) -> None:
        outputs = [
            AgentOutput(tokens={FAST: 1000, DEEP: 10}, cost_usd=costs[0]),
            AgentOutput(tokens={FAST: 500}, cost_usd=costs[1]),
        ]

        usage = a_meter(outputs, equal_prices()).usage()

        assert usage.cost == pytest.approx(1500 * FAST_PRICE + 10 * DEEP_PRICE)

    @pytest.mark.parametrize(
        "prices",
        [
            {FAST: (FAST_PRICE, DEEP_PRICE), DEEP: (DEEP_PRICE, DEEP_PRICE)},
            {FAST: (None, FAST_PRICE), DEEP: (DEEP_PRICE, DEEP_PRICE)},
            {FAST: (FAST_PRICE, None), DEEP: (DEEP_PRICE, DEEP_PRICE)},
            {FAST: (None, None), DEEP: (DEEP_PRICE, DEEP_PRICE)},
            {DEEP: (DEEP_PRICE, DEEP_PRICE)},
        ],
        ids=["unequal", "input-not-known", "output-not-known", "both-not-known", "model-missing"],
    )
    def test_a_price_that_cannot_be_applied_leaves_the_cost_not_known(
        self, prices: Dict[str, Tuple[Optional[float], Optional[float]]]
    ) -> None:
        outputs = [AgentOutput(tokens={FAST: 1000, DEEP: 10})]

        usage = a_meter(outputs, a_catalog(prices)).usage()

        assert usage.tokens == {FAST: 1000, DEEP: 10}
        assert usage.cost is None

    def test_no_catalogue_and_no_reported_cost_leave_the_cost_not_known(self) -> None:
        usage = a_meter([AgentOutput(tokens={FAST: 1000})]).usage()

        assert usage.tokens == {FAST: 1000}
        assert usage.cost is None

    def test_what_was_decided_is_logged_at_debug(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        meter = CallUsageMeter(equal_prices(), logging.getLogger("tests.call-usage-meter"))
        meter.add(AgentOutput(tokens={FAST: 1000}))

        meter.usage()

        assert logging.DEBUG in [record.levelno for record in caplog.records if record.name == "tests.call-usage-meter"]
