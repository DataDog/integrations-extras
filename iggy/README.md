# Agent Check: Apache Iggy

## Overview

[Apache Iggy][1] is a persistent message streaming platform. This check collects the metrics of an Iggy server:

- **Topics**: Size, message count, and size limit of each topic.
- **Clients**: Connected clients, client requests by command, and HTTP requests.
- **Storage**: Write-ahead log size, errors, and checkpoints, and file jobs.
- **Replication**: Under-replicated partitions, partitions that cannot commit a write, and the state of the links between nodes.

## Setup

### Installation

Follow the instructions below to install the Iggy check on your host. See [Use Community Integrations][2] to install it in a Docker environment.

1. [Download and launch the Datadog Agent][3].
2. Run the following command to install the Agent integration:

   ```shell
   datadog-agent integration install -t datadog-iggy==<INTEGRATION_VERSION>
   ```

3. Configure your integration in the same way as core [integrations][4].

### Configuration

Iggy serves its metrics at `/metrics` on the HTTP address, `http://localhost:3000/metrics` by default. The endpoint is enabled by default and requires a token.

1. Create a user for the Agent with the `read_servers` permission. Without this permission, the server does not send the metrics of each topic.

   ```shell
   iggy --username <ADMIN_USER> --password <ADMIN_PASSWORD> user create datadog <PASSWORD> --global-permissions read_servers
   ```

2. Create a personal access token as that user. The command prints the token.

   ```shell
   iggy --username datadog --password <PASSWORD> pat create datadog-agent
   ```

3. Write the token to a file that only the Agent user can read, for example `/etc/datadog-agent/iggy_token`.

4. Edit the `iggy.d/conf.yaml` file, in the `conf.d/` folder at the root of your [Agent's configuration directory][5]. See the [sample iggy.d/conf.yaml][6] for all available configuration options.

   ```yaml
   instances:
     - openmetrics_endpoint: http://localhost:3000/metrics
       auth_token:
         reader:
           type: file
           path: /etc/datadog-agent/iggy_token
         writer:
           type: header
           name: Authorization
           value: Bearer <TOKEN>
   ```

   Leave `<TOKEN>` as it is. The Agent replaces it with the content of the file.

5. [Restart the Agent][7].

In a cluster, configure one instance for each node. Each node reports its own view of the streams and topics, so use the maximum over the nodes and not the sum for metrics such as `iggy.topic_messages`. Sum `iggy.partitions_under_replicated` and `iggy.partitions_below_write_quorum` over the nodes.

### Validation

[Run the Agent's status subcommand][8] and look for `iggy` under the Checks section.

## Data Collected

### Metrics

See [metadata.csv][9] for a list of metrics provided by this integration. The metric names were checked with Iggy 0.10.0.

Most metrics have a `shard` tag, because each shard of the server keeps its own values.

### Service Checks

See [service_checks.json][10] for a list of service checks provided by this integration.

### Events

The Iggy integration does not include any events.

## Troubleshooting

If the check reports `401 Client Error`, the token is missing, expired, or deleted.

## Support

Need help? Contact [Apache Iggy support][11].

[1]: https://iggy.apache.org
[2]: https://docs.datadoghq.com/agent/guide/use-community-integrations/
[3]: https://app.datadoghq.com/account/settings/agent/latest
[4]: https://docs.datadoghq.com/getting_started/integrations/
[5]: https://docs.datadoghq.com/agent/guide/agent-configuration-files/#agent-configuration-directory
[6]: https://github.com/DataDog/integrations-extras/blob/master/iggy/datadog_checks/iggy/data/conf.yaml.example
[7]: https://docs.datadoghq.com/agent/guide/agent-commands/#start-stop-and-restart-the-agent
[8]: https://docs.datadoghq.com/agent/guide/agent-commands/#agent-status-and-information
[9]: https://github.com/DataDog/integrations-extras/blob/master/iggy/metadata.csv
[10]: https://github.com/DataDog/integrations-extras/blob/master/iggy/assets/service_checks.json
[11]: https://iggy.apache.org/community/
