# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)
from typing import Any, Callable

import pytest

from datadog_checks.base.stubs.aggregator import AggregatorStub

from .test_unit import ALL_METRICS


@pytest.mark.e2e
def test_e2e(
    dd_agent_check: Callable[..., Any],
    aggregator: AggregatorStub,
) -> None:
    """Run against a live exporter.

    Set E2E_OPENMETRICS_ENDPOINT to the exporter's /actuator/prometheus URL.
    Queue and exchange metrics only appear when the organisation has
    destinations, so only the exporter's own metrics are asserted here.
    """
    aggregator = dd_agent_check(rate=True)

    aggregator.assert_metric('anypoint_mq.last_scrape_timestamp_seconds', at_least=1)
    aggregator.assert_metric('anypoint_mq.scrape.errors.count', at_least=1)
