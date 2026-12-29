# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)

import pytest

from datadog_checks.base.constants import ServiceCheck
from datadog_checks.dev.utils import get_metadata_metrics
from datadog_checks.keycloak_metrics import KeycloakMetricsCheck

from .common import BAD_HOSTNAME_INSTANCE, EXPECTED_METRICS

pytestmark = [pytest.mark.unit]


def test_check(dd_run_check, aggregator, instance, mock_metrics):
    check = KeycloakMetricsCheck('keycloak_metrics', {}, [instance])
    dd_run_check(check)

    for metric_name in EXPECTED_METRICS:
        aggregator.assert_metric(metric_name)

    aggregator.assert_metrics_using_metadata(get_metadata_metrics())
    aggregator.assert_service_check('keycloak_metrics.openmetrics.health', ServiceCheck.OK)
    aggregator.assert_all_metrics_covered()


def test_connect_exception(dd_run_check, aggregator):
    with pytest.raises(Exception, match="Failed to resolve 'invalid-hostname'|Max retries exceeded"):
        check = KeycloakMetricsCheck('keycloak_metrics', {}, [BAD_HOSTNAME_INSTANCE])
        dd_run_check(check)

    aggregator.assert_service_check('keycloak_metrics.openmetrics.health', ServiceCheck.CRITICAL)


def test_empty_instance(dd_run_check):
    with pytest.raises(Exception, match='\nopenmetrics_endpoint\n  Field required'):
        check = KeycloakMetricsCheck('keycloak_metrics', {}, [{}])
        dd_run_check(check)
