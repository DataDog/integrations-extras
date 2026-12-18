# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)
from typing import Callable

import pytest

from datadog_checks.anypoint_mq import AnypointMqCheck
from datadog_checks.base.stubs.aggregator import AggregatorStub
from datadog_checks.base.types import InstanceType
from datadog_checks.dev.utils import get_metadata_metrics

QUEUE_METRICS = [
    'anypoint_mq.queue.messages_in_queue',
    'anypoint_mq.queue.messages_in_flight',
    'anypoint_mq.queue.messages_sent',
    'anypoint_mq.queue.messages_received',
    'anypoint_mq.queue.messages_acked',
    'anypoint_mq.queue.dequeue_rate_percent',
    'anypoint_mq.queue.stale_messages',
    'anypoint_mq.queue.info',
]

EXCHANGE_METRICS = [
    'anypoint_mq.exchange.messages_published',
    'anypoint_mq.exchange.messages_delivered',
]

ENV_USAGE_METRICS = [
    'anypoint_mq.usage.billable_units',
    'anypoint_mq.usage.api_requests',
    'anypoint_mq.usage.message_bytes',
    'anypoint_mq.usage.message_receipts',
]

ORG_USAGE_METRICS = [
    'anypoint_mq.org_usage.billable_units',
    'anypoint_mq.org_usage.api_requests',
    'anypoint_mq.org_usage.message_bytes',
    'anypoint_mq.org_usage.message_receipts',
]

AUDIT_METRICS = [
    'anypoint_mq.audit.changes',
    'anypoint_mq.audit.creates',
    'anypoint_mq.audit.updates',
    'anypoint_mq.audit.deletes',
]

EXPORTER_METRICS = [
    'anypoint_mq.scrape.errors.count',
    'anypoint_mq.scrape.duration_seconds.count',
    'anypoint_mq.scrape.duration_seconds.sum',
    'anypoint_mq.scrape.duration_seconds.max',
    'anypoint_mq.last_scrape_timestamp_seconds',
]

ALL_METRICS = (
    QUEUE_METRICS + EXCHANGE_METRICS + ENV_USAGE_METRICS + ORG_USAGE_METRICS + AUDIT_METRICS + EXPORTER_METRICS
)

# Per-window samples from the Anypoint MQ statistics API. These are NOT
# monotonic counters; submitting them as counts produces incorrect rates.
SAMPLED_GAUGES = [
    'anypoint_mq.queue.messages_sent',
    'anypoint_mq.queue.messages_received',
    'anypoint_mq.queue.messages_acked',
]

# Micrometer drops the '_total' suffix when registering these as gauges, so the
# scraped name has no suffix even though the meter is declared with one. If a
# future exporter build changes that, these assertions fail rather than the
# metrics silently disappearing.
SUFFIXLESS_GAUGES = [
    'anypoint_mq.org_usage.billable_units',
    'anypoint_mq.usage.billable_units',
    'anypoint_mq.audit.changes',
]


def _run(dd_run_check: Callable[..., None], instance: InstanceType) -> None:
    check = AnypointMqCheck('anypoint_mq', {}, [instance])
    dd_run_check(check)


def test_all_mapped_metrics_are_collected(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
) -> None:
    _run(dd_run_check, instance)

    for metric in ALL_METRICS:
        aggregator.assert_metric(metric, at_least=1)

    aggregator.assert_metrics_using_metadata(get_metadata_metrics())
    aggregator.assert_all_metrics_covered()


@pytest.mark.parametrize('metric', SAMPLED_GAUGES)
def test_sampled_throughput_metrics_are_gauges_not_counts(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
    metric: str,
) -> None:
    """Regression guard.

    The exporter publishes sent/received/acked as gauges because each value is
    a sample over the collection window rather than a cumulative total. If they
    are ever reclassified as counts, rate calculations silently become wrong.
    """
    _run(dd_run_check, instance)
    aggregator.assert_metric(metric, metric_type=aggregator.GAUGE, at_least=1)


@pytest.mark.parametrize('metric', SUFFIXLESS_GAUGES)
def test_usage_and_audit_metrics_are_gauges(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
    metric: str,
) -> None:
    _run(dd_run_check, instance)
    aggregator.assert_metric(metric, metric_type=aggregator.GAUGE, at_least=1)


@pytest.mark.parametrize('tag_prefix', ['environment:', 'region:', 'org:', 'queue_name:'])
def test_queue_metrics_carry_identifying_tags(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
    tag_prefix: str,
) -> None:
    _run(dd_run_check, instance)
    aggregator.assert_metric_has_tag_prefix('anypoint_mq.queue.messages_in_queue', tag_prefix)


def test_exchange_metrics_carry_exchange_name(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
) -> None:
    _run(dd_run_check, instance)
    aggregator.assert_metric_has_tag_prefix('anypoint_mq.exchange.messages_published', 'exchange_name:')


@pytest.mark.parametrize('metric', ENV_USAGE_METRICS)
def test_environment_usage_is_scoped_per_environment(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
    metric: str,
) -> None:
    """Environment-level usage must be broken down by environment."""
    _run(dd_run_check, instance)
    aggregator.assert_metric_has_tag_prefix(metric, 'environment:')
    aggregator.assert_metric_has_tag_prefix(metric, 'org:')


@pytest.mark.parametrize('metric', ORG_USAGE_METRICS + AUDIT_METRICS)
def test_org_level_metrics_are_tagged_by_org(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
    metric: str,
) -> None:
    """Organization-wide aggregates carry org only, with no environment split."""
    _run(dd_run_check, instance)
    aggregator.assert_metric_has_tag_prefix(metric, 'org:')


def test_queue_info_exposes_queue_attributes(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
) -> None:
    """The info gauge is always 1; its value is the attributes it carries."""
    _run(dd_run_check, instance)
    for tag_prefix in ('is_dlq:', 'is_fifo:', 'ttl:', 'max_deliveries:'):
        aggregator.assert_metric_has_tag_prefix('anypoint_mq.queue.info', tag_prefix)


def test_health_service_check_is_ok(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics: None,
) -> None:
    _run(dd_run_check, instance)
    aggregator.assert_service_check('anypoint_mq.openmetrics.health', AnypointMqCheck.OK, count=1)


def test_queue_size_bytes_is_mapped(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
    mock_metrics_queue_size: None,
) -> None:
    """queue.size_bytes is conditional on the statistics API returning a size.

    It is absent from the main capture because every queue there was empty, so
    it gets its own fixture rather than going unverified.
    """
    _run(dd_run_check, instance)

    aggregator.assert_metric('anypoint_mq.queue.size_bytes', metric_type=aggregator.GAUGE, at_least=1)
    for tag_prefix in ('queue_name:', 'environment:', 'region:'):
        aggregator.assert_metric_has_tag_prefix('anypoint_mq.queue.size_bytes', tag_prefix)
    aggregator.assert_metrics_using_metadata(get_metadata_metrics())


def test_unreachable_exporter_reports_critical(
    dd_run_check: Callable[..., None],
    aggregator: AggregatorStub,
    instance: InstanceType,
) -> None:
    """No mock_metrics fixture: nothing is listening, so the check must fail loudly."""
    check = AnypointMqCheck('anypoint_mq', {}, [instance])
    with pytest.raises(Exception):
        dd_run_check(check)

    aggregator.assert_service_check('anypoint_mq.openmetrics.health', AnypointMqCheck.CRITICAL, count=1)
