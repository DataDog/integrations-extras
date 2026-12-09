# Agent Check: Anypoint MQ

## Overview

Anypoint Monitoring and the existing MuleSoft integrations for Datadog are
application- and trace-centric: they report how your Mule applications behave.
They do not report what is happening **inside your queues**.

This integration closes that gap. The [Anypoint MQ Prometheus Exporter][1] runs
inside your network, auto-discovers every organization, environment, queue and
exchange across all Anypoint MQ regions, and exposes queue-level telemetry that
the Datadog Agent collects through its OpenMetrics check.

What it surfaces:

- **Backlog and consumer health** - queue depth and in-flight messages. A rising
  depth alongside flat throughput is the signature of a stopped or stuck
  consumer, and it is alertable as soon as the data lands.
- **Dead-letter visibility** - DLQ depth as a first-class signal rather than
  something you discover during an incident.
- **Queue configuration** - FIFO, DLQ status, TTL and max-deliveries exposed as
  tags, so a queue that was reconfigured is attributable.
- **Exchange activity** - messages published to, and delivered from, message
  exchanges.

## Setup

### Installation

1. Deploy the [Anypoint MQ Prometheus Exporter][1] somewhere that can reach both
   the Anypoint Platform APIs and your Datadog Agent. A Docker image and
   configuration reference are provided in the repository.

2. Create an Anypoint Platform [connected app][2] with read access to MQ
   statistics, and supply its credentials to the exporter:

   ```text
   ANYPOINT_CLIENT_ID=<CLIENT_ID>
   ANYPOINT_CLIENT_SECRET=<CLIENT_SECRET>
   ANYPOINT_ORG_ID=<ORGANIZATION_ID>
   ```

3. Install the integration on your Agent host:

   ```shell
   datadog-agent integration install -t datadog-anypoint_mq==1.0.0
   ```

### Configuration

1. Edit `anypoint_mq.d/conf.yaml` in your Agent's `conf.d/` directory and point
   it at the exporter:

   ```yaml
   init_config:

   instances:
     - openmetrics_endpoint: http://<EXPORTER_HOST>:8080/actuator/prometheus
   ```

   Anypoint MQ publishes statistics on a one-minute cadence, so collecting more
   frequently than that returns repeated samples.

2. [Restart the Agent][3].

### Validation

Run the [Agent's status subcommand][4] and look for `anypoint_mq` under the
Checks section.

## Data Collected

### Metrics

See [metadata.csv][5] for the full list of metrics this integration provides.

Note that `anypoint_mq.queue.messages_sent`, `.messages_received` and
`.messages_acked` are submitted as **gauges**, not counts. Each value is a
sample over the collection window returned by the Anypoint MQ statistics API
rather than a monotonic counter.

### Service Checks

**anypoint_mq.openmetrics.health**

Returns `CRITICAL` if the Agent cannot reach the exporter's metrics endpoint,
otherwise `OK`.

### Events

The Anypoint MQ integration does not include any events.

## Troubleshooting

**No queue or exchange metrics appear.** The exporter only emits metrics for
destinations it can discover. Confirm the connected app has access to the
environments you expect, and check the exporter's own
`anypoint_mq.scrape.errors` metric and logs.

**Metrics stop updating.** Compare `anypoint_mq.last_scrape_timestamp_seconds`
against the current time. If it is stale, the exporter is not completing
collection cycles; its logs will say why.

Need help? Contact [Netflexity support](mailto:support@netflexity.com).

## Support

For support or feature requests, contact Netflexity:

- Email: [support@netflexity.com](mailto:support@netflexity.com)
- Website: [netflexity.com][6]

[1]: https://github.com/netflexity/anypoint-mq-prometheus-exporter
[2]: https://docs.mulesoft.com/access-management/connected-apps-overview
[3]: https://docs.datadoghq.com/agent/configuration/agent-commands/#start-stop-and-restart-the-agent
[4]: https://docs.datadoghq.com/agent/configuration/agent-commands/#agent-status-and-information
[5]: https://github.com/DataDog/integrations-extras/blob/master/anypoint_mq/metadata.csv
[6]: https://netflexity.com
