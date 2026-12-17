# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)

# Maps the Prometheus metric names exposed by the Anypoint MQ Prometheus
# Exporter to Datadog metric suffixes. '__NAMESPACE__' on the check prepends
# 'anypoint_mq.', so values here are suffixes only.
#
# This map was derived from live exporter output, not from source constants.
# Two things that differ from what the Java source suggests:
#
#  * Micrometer drops the '_total' suffix when registering these as gauges, so
#    the scraped name is 'anypoint_mq_org_usage_billable_units' even though the
#    meter is declared as '..._billable_units_total'.
#  * messages_sent / messages_received / messages_acked are GAUGES, not
#    counters. They are per-window samples from the Anypoint MQ statistics API,
#    so treating them as counts produces incorrect rates.

METRIC_MAP = {
    # Queue telemetry
    'anypoint_mq_queue_messages_in_queue': 'queue.messages_in_queue',
    'anypoint_mq_queue_messages_in_flight': 'queue.messages_in_flight',
    'anypoint_mq_queue_messages_sent': 'queue.messages_sent',
    'anypoint_mq_queue_messages_received': 'queue.messages_received',
    'anypoint_mq_queue_messages_acked': 'queue.messages_acked',
    'anypoint_mq_queue_dequeue_rate_percent': 'queue.dequeue_rate_percent',
    # Emitted only when the Anypoint MQ statistics API returns a queue size;
    # the exporter guards on `stats.getQueueSize() != null`. Absent from
    # metrics.txt because every queue in that organization was empty, so it is
    # covered by tests/fixtures/metrics_queue_size.txt instead.
    'anypoint_mq_queue_size_bytes': 'queue.size_bytes',
    # Messages seen in two consecutive non-destructive browses of the same queue,
    # i.e. sitting unconsumed. Mirrors MuleSoft's q-qmsg-detect-stale-messages.
    'anypoint_mq_queue_stale_messages': 'queue.stale_messages',
    # Queue metadata info gauge (always 1; attributes carried as tags).
    # Mapped to 'queue.info' rather than 'queue' to avoid a metric name that is
    # also a prefix of the queue.* family.
    'anypoint_mq_queue': 'queue.info',
    # Exchange telemetry
    'anypoint_mq_exchange_messages_published': 'exchange.messages_published',
    'anypoint_mq_exchange_messages_delivered': 'exchange.messages_delivered',
    # Usage and billing, per environment
    'anypoint_mq_usage_billable_units': 'usage.billable_units',
    'anypoint_mq_usage_api_requests': 'usage.api_requests',
    'anypoint_mq_usage_message_bytes': 'usage.message_bytes',
    'anypoint_mq_usage_message_receipts': 'usage.message_receipts',
    # Usage and billing, aggregated across the organization
    'anypoint_mq_org_usage_billable_units': 'org_usage.billable_units',
    'anypoint_mq_org_usage_api_requests': 'org_usage.api_requests',
    'anypoint_mq_org_usage_message_bytes': 'org_usage.message_bytes',
    'anypoint_mq_org_usage_message_receipts': 'org_usage.message_receipts',
    # Configuration change tracking, from the MQ audit log
    'anypoint_mq_audit_changes': 'audit.changes',
    'anypoint_mq_audit_creates': 'audit.creates',
    'anypoint_mq_audit_updates': 'audit.updates',
    'anypoint_mq_audit_deletes': 'audit.deletes',
    # Exporter health. 'anypoint_mq_scrape_errors_total' is a true counter;
    # OpenMetricsV2 strips '_total' and submits '.count'.
    'anypoint_mq_scrape_errors': 'scrape.errors',
    'anypoint_mq_scrape_duration_seconds': 'scrape.duration_seconds',
    # Micrometer exposes a separate '_max' gauge alongside the summary.
    'anypoint_mq_scrape_duration_seconds_max': 'scrape.duration_seconds.max',
    'anypoint_mq_last_scrape_timestamp_seconds': 'last_scrape_timestamp_seconds',
}
