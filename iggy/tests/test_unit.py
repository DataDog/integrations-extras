import pytest

from datadog_checks.base.constants import ServiceCheck
from datadog_checks.dev.utils import get_metadata_metrics
from datadog_checks.iggy import IggyCheck

from .common import METRICS_URL, get_expected_metrics, get_fixture_path

pytestmark = [pytest.mark.unit]

ENDPOINT_TAG = f'endpoint:{METRICS_URL}'


def test_metrics(dd_run_check, aggregator, mock_http_response, check):
    mock_http_response(file_path=get_fixture_path('metrics.txt'))
    dd_run_check(check)

    for metric in get_expected_metrics():
        aggregator.assert_metric(metric, at_least=1)

    aggregator.assert_all_metrics_covered()
    aggregator.assert_metrics_using_metadata(
        get_metadata_metrics(), check_submission_type=True, check_symmetric_inclusion=True
    )
    aggregator.assert_service_check('iggy.openmetrics.health', ServiceCheck.OK)


def test_values_and_tags(dd_run_check, aggregator, mock_http_response, check):
    mock_http_response(file_path=get_fixture_path('metrics.txt'))
    dd_run_check(check)

    aggregator.assert_metric('iggy.streams', value=1, metric_type=aggregator.GAUGE, tags=[ENDPOINT_TAG])
    aggregator.assert_metric(
        'iggy.topic_messages',
        value=5,
        metric_type=aggregator.GAUGE,
        tags=[ENDPOINT_TAG, 'stream:shop', 'topic:orders'],
    )
    for shard in ('0', '1'):
        aggregator.assert_metric(
            'iggy.fetches.count',
            value=0,
            metric_type=aggregator.MONOTONIC_COUNT,
            tags=[ENDPOINT_TAG, f'shard:{shard}'],
        )
    aggregator.assert_metric(
        'iggy.frame_drops.count',
        value=1,
        metric_type=aggregator.MONOTONIC_COUNT,
        tags=[ENDPOINT_TAG, 'reason:full', 'shard:0', 'variant:consensus'],
    )


def test_counters_with_the_type_on_the_total_name(dd_run_check, aggregator, mock_http_response, check):
    """The Prometheus format puts the type on the `_total` name, and the parser then removes the suffix."""
    mock_http_response('# TYPE http_requests_total counter\nhttp_requests_total 7\n')
    dd_run_check(check)

    aggregator.assert_metric(
        'iggy.http_requests.count', value=7, metric_type=aggregator.MONOTONIC_COUNT, tags=[ENDPOINT_TAG]
    )


def test_unauthorized(dd_run_check, aggregator, mock_http_response, check):
    mock_http_response(status_code=401)
    with pytest.raises(Exception, match='401 Client Error'):
        dd_run_check(check)

    aggregator.assert_service_check('iggy.openmetrics.health', ServiceCheck.CRITICAL)


def test_empty_instance(dd_run_check):
    with pytest.raises(Exception, match='\nopenmetrics_endpoint\n  Field required'):
        dd_run_check(IggyCheck('iggy', {}, [{}]))
