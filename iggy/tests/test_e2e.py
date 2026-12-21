import pytest

from datadog_checks.base.constants import ServiceCheck
from datadog_checks.dev.utils import get_metadata_metrics

from .common import get_expected_metrics
from .test_integration import NOT_IN_ENVIRONMENT


@pytest.mark.e2e
def test_e2e(dd_agent_check, aggregator):
    dd_agent_check(rate=True)

    for metric in get_expected_metrics() - NOT_IN_ENVIRONMENT:
        aggregator.assert_metric(metric, at_least=1)

    aggregator.assert_metrics_using_metadata(get_metadata_metrics())
    aggregator.assert_service_check('iggy.openmetrics.health', ServiceCheck.OK)
