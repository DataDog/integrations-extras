# Modal

## Overview

[Modal][1] lets you run generative AI models, large-scale batch jobs, job
queues, and much more. This integration collects logs (stdout/stderr logging
from your modal applications, or audit logs for your account) that you can
visualize through Datadog dashboards and set up alerts for with Datadog
monitors.

## Setup

### Installation

To set up the Modal integration:

1. Navigate to the [**Modal** tile][2] on the Datadog Integrations page and
   click **Install Integration**.

2. Click **Connect Accounts** to begin authorization of this integration. You
   will be redirected to log into [Modal][1], and once logged in, you'll be
   redirected to the Datadog authorization page.

3. Click the **Authorize** button to complete setup.

Logs and metrics from your Modal apps should now start appearing in Datadog.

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

`modal.input_events.queued_requests` and `modal.input_events.running_requests` report
the requests queued for and running on a Modal Server, and
`modal.input_events.input_queue_time_us` reports how long each request waited. Input
event metrics from a Server that queues requests include the `queue_outcome` tag, which
records whether a request was dispatched to a container, refused because the queue was
full or timed out, passed through a container's refusal, or abandoned by the client.

`modal.function.pending_inputs` and `modal.function.running_inputs` report the inputs
waiting to run and running on a Modal Function, and `modal.input_events.coldstart_time_us`
reports the cold start time of the container each input ran on.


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

