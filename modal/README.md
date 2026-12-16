# Modal

## Overview

[Modal][1] lets you run generative AI models, large-scale batch jobs, job
queues, and much more. This integration collects logs (stdout/stderr logging
from your modal applications, or audit logs for your account) that you can
visualize through Datadog dashboards and set up alerts for with Datadog
monitors. Organizations with inference setup enabled can also save Modal credentials for model inference in AI Gateway and Agent Observability.

## Setup

### Logs and metrics

If the Configure page shows multiple tabs, select **Logs & metrics**.

1. Navigate to the [**Modal** tile][2] on the Datadog Integrations page and
   click **Install Integration**.

2. Click **Connect Accounts** to begin authorization of this integration. You
   will be redirected to log into [Modal][1], and once logged in, you'll be
   redirected to the Datadog authorization page.

3. Click the **Authorize** button to complete setup.

Logs and metrics from your Modal apps should now start appearing in Datadog.

### Model inference in AI Gateway and Agent Observability

This option is available only in organizations with Modal inference setup enabled. Telemetry authorization is optional.

1. Create a [Modal Proxy Token](https://modal.com/docs/guide/webhook-proxy-auth) with access to the environment that hosts your model.
2. On the Modal tile, select **Configure** > **AI Gateway & Agent Observability** and add an account.
3. Enter the token ID and secret together as `wk-<id>.ws-<secret>` in **Proxy Token**.
4. For shared Model APIs, leave **Direct endpoint URL** blank. In AI Gateway, select the region on the provider. For a direct deployment, enter its HTTPS service URL, such as `https://my-endpoint.us-west.modal.direct/v1`. Save a separate account for each direct URL.

Saving an inference account does not authorize telemetry collection. To remove an inference credential, delete that account from **AI Gateway & Agent Observability**. You can revoke the token separately in Modal.

## Data Collected

### Logs

Modal collects all application (stdout/stderr logging for functions) and audit logs.

### Events

Modal does not include any events.

### Metrics

See [metadata.csv][5] for a list of metrics provided by this integration.

`modal.gpu.count` reports the number of GPUs attached to each container, or zero
for CPU containers. Container resource metrics from GPU containers include the
`gpu_billing_type` tag when the billing type is recognized. This tag identifies the
billed GPU class (for example, `H100`), which may differ from the physical GPU model
when a workload is scheduled onto a newer GPU.

`modal.network.egress.bytes` and `modal.network.ingress.bytes` report the bytes
each container sent and received over the network during each sample window.
They are count metrics, so summing them gives the traffic over any time range.

Container metrics from Modal Sandboxes include the `sandbox_id` tag.

LLM serving metrics are available for some environments. They are aggregated
per Function each minute:
`modal.llm.time_to_first_token`, `modal.llm.time_per_output_token`, and
`modal.llm.e2e_latency` (latency histograms, in seconds), `modal.llm.tokens`
(a count, tagged `token_type:input` or `token_type:output`), and
`modal.managed.gpu.count`.


## Uninstallation

Once this integration has been uninstalled, any previous authorizations are
revoked and logs/metrics stop being emitted to Datadog.

1. Navigate to the [Modal metrics settings page](http://modal.com/settings/metrics)
   and select **Delete Datadog Integration**.
2. On the **Configure** tab in the Modal integration tile in Datadog,
   click **Uninstall Integration**.
3. Confirm that you want to uninstall the integration.
4. Ensure that all API keys associated with this integration have been
   disabled by searching for the integration name on the [API Keys][4]
   page.

## Troubleshooting

Need help? Contact [Modal support][3].

[1]: https://modal.com
[2]: /integrations?integrationId=modal
[3]: mailto:support@modal.com
[4]: /organization-settings/api-keys?filter=Modal
[5]: https://github.com/DataDog/integrations-extras/blob/master/modal/metadata.csv

