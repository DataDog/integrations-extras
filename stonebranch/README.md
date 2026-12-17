# Agent Check: Stonebranch

## Overview

Stonebranch Universal Automation Center (UAC) is an enterprise workload automation platform used to orchestrate, schedule, and monitor complex workflows across distributed systems, applications, and infrastructure.

The Stonebranch integration collects metrics from the Universal Controller (UC) Prometheus endpoint. Operations, SRE, and platform teams can use these metrics in Datadog to monitor automation health, execution activity, and system capacity.

The integration collects a curated set of core UC metrics by default and supports optional metric groups for JVM, process, and license metrics. Metrics include the labels that the UC emits, so you can build workflow-, agent-, and controller-centric dashboards.

The integration collects the following Datadog telemetry types:
- **Metrics**: Task executions, workflow outcomes, agent and Opswise Message Service (OMS) status, controller health, database pools, and license usage.

With this integration, teams can proactively detect automation failures, capacity constraints, and infrastructure issues that affect workload execution.


## Setup

The Stonebranch check is not included in the [Datadog Agent][1] package, so you need to install it.

### Installation

For Agent v7.21+ / v6.21+, follow these instructions to install the Stonebranch check on your host. See [Use Community Integrations][4] to install with the Docker Agent or earlier versions of the Agent.

1. Run the following command to install the Agent integration:

   ```shell
   datadog-agent integration install -t datadog-stonebranch==<INTEGRATION_VERSION>
   ```

2. Configure your integration similar to core integrations. See the Configuration section for details.

### Configuration

1. Edit the `stonebranch.d/conf.yaml` file in the `conf.d/` directory of your Datadog Agent configuration.

   The Universal Controller exposes metrics through its Prometheus endpoint, and the Agent must be able to authenticate to it.

   Minimal configuration example:
   ```yaml
   instances:
     - openmetrics_endpoint: https://stonebranch.controller/uc/resources/metrics

       auth_type: basic
       username: <USERNAME>
       password: <PASSWORD>

       metric_groups:
         - jvm
         - process

       tags:
         - env:prod
         - service:stonebranch
   ```

   * Default metrics are collected unless excluded with `exclude_metric_names`.
   * Optional metric groups are enabled with `metric_groups`.

   See the [sample stonebranch.d/conf.yaml][5] for all available configuration options. For the complete list of metrics that the UC provides, see the [Stonebranch documentation][2].

2. Restart the Datadog Agent.


### Metric groups

The Stonebranch integration always collects a curated set of core Universal Automation Center (UAC) metrics by default. These metrics provide visibility into task execution, workflows, controller health, agents, OMS connectivity, and overall system status.

Additional metrics are organized into **opt-in metric groups**. These groups allow you to selectively enable deeper visibility without collecting unnecessary metrics by default.

Metric groups are enabled using the `metric_groups` option in the instance configuration.

#### Available metric groups

The following metric groups are supported:

* `jvm`: Collects JVM-level metrics for the Universal Controller, including thread counts and memory usage.

* `process`: Collects operating system process metrics such as CPU usage, resident memory, and open file descriptors for controller processes.

* `license_details`: Collects detailed license consumption metrics, including agent counts, cluster nodes, task definitions, and monthly execution usage.

#### Enable metric groups

To enable one or more metric groups, add the `metric_groups` option to your instance configuration:
```yaml
instances:
  - openmetrics_endpoint: https://stonebranch.controller/uc/resources/metrics

    auth_type: basic
    username: <USERNAME>
    password: <PASSWORD>

    metric_groups:
      - jvm
      - process
```

Metric groups are additive. When enabled, the metrics in the selected groups are collected in addition to the default Stonebranch metrics.

#### Exclude individual metrics

To exclude specific metrics, use the `exclude_metric_names` option:
```yaml
exclude_metric_names:
  - uc_build_info
```

This option removes metrics by exact Prometheus metric name and is applied after all default and group-based metrics have been selected.

The `exclude_metric_names` option and other OpenMetrics filtering options, such as regex-based exclusions and label-based filtering, are described in the sample configuration file.

### Validation

Run the Agent status command and verify that `stonebranch` appears under the **Checks** section:
```shell
datadog-agent status
```


## Data Collected

### Metrics

The integration collects a curated set of Stonebranch metrics by default, including task execution counts, workflow status, agent and OMS health, and controller-level statistics.

Optional metric groups provide additional coverage:

* JVM metrics
* Process-level resource metrics
* License consumption and capacity metrics

See [metadata.csv][6] for a list of metrics provided by this integration.

### Events

The Stonebranch integration does not include any events.

### Service Checks

See [service_checks.json][7] for a list of service checks provided by this integration.

## Support

Need help? Contact [Stonebranch support][3].


[1]: /account/settings/agent/latest
[2]: https://stonebranchdocs.atlassian.net/wiki/spaces/UC79/pages/1614446871/Universal+Controller+-+Provided+Metrics
[3]: https://www.stonebranch.com/contact
[4]: https://docs.datadoghq.com/agent/guide/use-community-integrations/
[5]: https://github.com/DataDog/integrations-extras/blob/master/stonebranch/datadog_checks/stonebranch/data/conf.yaml.example
[6]: https://github.com/DataDog/integrations-extras/blob/master/stonebranch/metadata.csv
[7]: https://github.com/DataDog/integrations-extras/blob/master/stonebranch/assets/service_checks.json
