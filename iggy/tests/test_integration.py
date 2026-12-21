import pytest

from datadog_checks.base.constants import ServiceCheck
from datadog_checks.dev.utils import get_metadata_metrics
from datadog_checks.iggy import IggyCheck

from .common import EVENT_ONLY_METRICS, METRICS_URL, get_expected_metrics

pytestmark = [pytest.mark.integration]

# The tests only use the HTTP API, and this metric counts the requests of the other clients.
NOT_IN_ENVIRONMENT = EVENT_ONLY_METRICS | {'iggy.client_requests.count'}


def test_metrics(dd_run_check, aggregator, dd_environment):
    dd_run_check(IggyCheck('iggy', {}, [dd_environment]))

    for metric in get_expected_metrics() - NOT_IN_ENVIRONMENT:
        aggregator.assert_metric(metric, at_least=1)

    aggregator.assert_all_metrics_covered()
    aggregator.assert_metrics_using_metadata(get_metadata_metrics(), check_submission_type=True)
    aggregator.assert_metric(
        'iggy.topic_messages', value=5, tags=[f'endpoint:{METRICS_URL}', 'stream:shop', 'topic:orders']
    )
    aggregator.assert_service_check('iggy.openmetrics.health', ServiceCheck.OK)


def test_token_file(dd_run_check, aggregator, dd_environment, tmp_path):
    token_file = tmp_path / 'token'
    token_file.write_text(dd_environment['extra_headers']['Authorization'].removeprefix('Bearer '))
    instance = {
        'openmetrics_endpoint': METRICS_URL,
        'auth_token': {
            'reader': {'type': 'file', 'path': str(token_file)},
            'writer': {'type': 'header', 'name': 'Authorization', 'value': 'Bearer <TOKEN>'},
        },
    }
    dd_run_check(IggyCheck('iggy', {}, [instance]))

    aggregator.assert_metric('iggy.topic_messages', at_least=1)


@pytest.mark.usefixtures('dd_environment')
def test_no_token(dd_run_check, aggregator, instance):
    with pytest.raises(Exception, match='401 Client Error'):
        dd_run_check(IggyCheck('iggy', {}, [instance]))

    aggregator.assert_service_check('iggy.openmetrics.health', ServiceCheck.CRITICAL)
