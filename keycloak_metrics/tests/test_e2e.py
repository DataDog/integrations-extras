# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)

import pytest

from datadog_checks.base.constants import ServiceCheck
from datadog_checks.dev.utils import get_metadata_metrics

from .common import EXPECTED_METRICS


@pytest.mark.e2e
def test_e2e_service_check_ok(dd_agent_check, aggregator, instance, mock_metrics):
    dd_agent_check(instance)
    aggregator.assert_service_check('keycloak_metrics.openmetrics.health', ServiceCheck.OK)


@pytest.mark.e2e
def test_e2e_assert_metrics(dd_agent_check, aggregator, instance, mock_metrics):
    aggregator = dd_agent_check(instance, rate=True)
    for metric_name in EXPECTED_METRICS:
        aggregator.assert_metric(metric_name, at_least=0)
    aggregator.assert_all_metrics_covered()
    aggregator.assert_metrics_using_metadata(get_metadata_metrics())
