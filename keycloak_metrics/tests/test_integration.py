import pytest

from datadog_checks.base.constants import ServiceCheck
from datadog_checks.keycloak_metrics import KeycloakMetricsCheck


@pytest.mark.integration
@pytest.mark.usefixtures('dd_environment')
def test_connect_ok(dd_run_check, aggregator, instance):
    check = KeycloakMetricsCheck('keycloak_metrics', {}, [instance])
    dd_run_check(check)
    aggregator.assert_service_check('keycloak_metrics.openmetrics.health', ServiceCheck.OK)
