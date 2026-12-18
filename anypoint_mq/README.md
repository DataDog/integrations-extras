# Agent Check: Anypoint MQ

## Overview

This integration monitors [Anypoint MQ][7] queues and exchanges. The [Anypoint MQ Prometheus Exporter][1] runs
inside your network and discovers every organization, environment, queue, and
exchange across all Anypoint MQ regions. The Datadog Agent collects the exporter's
metrics through its OpenMetrics check.

This integration collects the following data:

- **Backlog and consumer health**: Queue depth and in-flight messages. A rising
  depth alongside flat throughput indicates a stopped or stuck consumer.
- **Dead-letter queue (DLQ) visibility**: DLQ depth, so you can alert on
  dead-letter backlogs.
- **Queue configuration**: FIFO, DLQ status, TTL, and maximum deliveries as
  tags, so you can see when a queue's configuration changes.
- **Exchange activity**: Messages published to, and delivered from, message
  exchanges.

## Setup

### Installation

1. Deploy the [Anypoint MQ Prometheus Exporter][1] on a host that can reach both
   the Anypoint Platform APIs and your Datadog Agent. A Docker image and
   configuration reference are provided in the repository.

2. Create an Anypoint Platform [connected app][2] with the following scopes, and
   supply its credentials to the exporter:

   - **View Environment** and **View Organization**: discovery of organizations,
     environments, queues, and exchanges.
   - **Anypoint MQ Admin** and **Anypoint MQ Stats**: queue and exchange metrics.

   The `anypoint_mq.usage.*` and `anypoint_mq.org_usage.*` metrics are read from an
   organization-level endpoint. Without organization administrator access, those
   metric groups are not collected while the rest continue to work.

   ```text
   ANYPOINT_CLIENT_ID=<CLIENT_ID>
   ANYPOINT_CLIENT_SECRET=<CLIENT_SECRET>
   ANYPOINT_ORG_ID=<ORGANIZATION_ID>
   ```

3. Restrict network access to the exporter. Its HTTP server has no
   authentication of its own, so bind it to localhost or a private interface, or
   firewall the port so that only the Datadog Agent can reach it. The exporter's
   demo loader routes, which can modify queue contents, are disabled by default
   and are not needed for metrics collection.

4. Install the integration on your Agent host:

   ```shell
   datadog-agent integration install -t datadog-anypoint_mq==<INTEGRATION_VERSION>
   ```

### Configuration

1. Edit `anypoint_mq.d/conf.yaml` in your Agent's `conf.d/` directory and point
   it at the exporter:

   ```yaml
   init_config:

   instances:
     - openmetrics_endpoint: http://<EXPORTER_HOST>:9101/actuator/prometheus
       min_collection_interval: 300
   ```

   The exporter listens on port `9101` by default, configurable with its `PORT`
   environment variable.

   The exporter refreshes its metrics every `SCRAPE_INTERVAL_SECONDS` (300 by
   default), so `min_collection_interval` is set to match. Collecting more
   frequently returns the same values repeatedly.

2. [Restart the Agent][3].

### Validation

Run the [Agent's status subcommand][4] and look for `anypoint_mq` under the
Checks section.

## Data collected

### Metrics

See [metadata.csv][5] for the full list of metrics this integration provides.

**Note**: `anypoint_mq.queue.messages_sent`, `anypoint_mq.queue.messages_received`,
and `anypoint_mq.queue.messages_acked` are submitted as gauges, not counts. Each
value is a sample over the collection window returned by the Anypoint MQ
statistics API rather than a monotonic counter.

### Events

The Anypoint MQ integration does not include any events.

### Service checks

**anypoint_mq.openmetrics.health**

Returns `CRITICAL` if the Agent cannot reach the exporter's metrics endpoint.
Otherwise, returns `OK`.

## Troubleshooting

**No queue or exchange metrics appear.** The exporter only emits metrics for
destinations it can discover. Confirm the connected app has access to the
environments you expect, and check the exporter's own
`anypoint_mq.scrape.errors` metric and logs.

**Metrics stop updating.** Compare `anypoint_mq.last_scrape_timestamp_seconds`
against the current time. If it is stale, the exporter is not completing
collection cycles. Check the exporter logs for the cause.

## Support

For support or feature requests, contact Netflexity:

- Email: [support@netflexity.com](mailto:support@netflexity.com)
- Website: [netflexity.com][6]

[1]: https://github.com/netflexity/netflexity-anypoint-mq-prometheus-exporter
[2]: https://docs.mulesoft.com/access-management/connected-apps-overview
[3]: https://docs.datadoghq.com/agent/configuration/agent-commands/#start-stop-and-restart-the-agent
[4]: https://docs.datadoghq.com/agent/configuration/agent-commands/#agent-status-and-information
[5]: https://github.com/DataDog/integrations-extras/blob/master/anypoint_mq/metadata.csv
[6]: https://netflexity.com
[7]: https://docs.mulesoft.com/mq/
