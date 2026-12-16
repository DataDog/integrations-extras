# Vercel

![datadog-integration][1]

## Overview

[Vercel][2] is a deployment and collaboration platform that enables frontend developers to build high-performance websites and applications. Vercel is also the creator of Next.js, a React framework developed in collaboration with engineers at Google and Facebook in 2016. Vercel users can leverage a built-in deployment tool that manages the build and rendering process, as well as a proprietary [Edge Network][3] that caches their sites for fast retrieval. Additionally, Vercel offers [Serverless Functions][4], which allow users to deploy serverless code to accomplish essential backend processes like user authentication, form submission, and database queries.

Integrate Vercel with Datadog to:

- View and parse your application logs using [Datadog's Log Management][5]
- See the number of requests and 4xx/5xx HTTP errors to your serverless applications and APIs running on Vercel
- Monitor frontend and [Vercel Functions][9] performance with [Datadog Synthetics][6]
- Trace requests across your Vercel Functions with [Datadog APM][14]
- Group errors from your Vercel Functions into issues with [Datadog Error Tracking][15]

## Setup

The Datadog integration for Vercel is installed from the Vercel Marketplace.

### Install Datadog from the Vercel Marketplace

1. Sign in to Vercel, then open the [Datadog listing in the Vercel Marketplace][7] and select **Connect Account**.

2. Select the Vercel team in which you want to install the integration.

3. Select which projects to monitor: either all projects or a specific subset.

4. Select **Connect Account**. After Vercel provisions the integration, you are redirected to the **Configure Vercel for Serverless** page in Datadog.

### Configure the integration

On the **Configure Vercel for Serverless** page, complete the following steps:

1. **Select API Key** - Select **Create New** to create a dedicated key for this integration, or choose an existing API key.

2. **Enable Vercel Log Drain for Log Management** - Toggle **Log Drain** on to forward logs from your Vercel apps to Datadog. Set the sampling percentage (1-100%) for the share of logs to forward.

3. **Set Log Sources** - Select which Vercel log sources to forward. At least one is required:
   - **Static**: CDN and static asset request logs
   - **Lambda**: Serverless Function execution logs
   - **Build**: Build output logs
   - **Edge**: Edge Function and Edge Middleware logs
   - **External**: Logs from external services routed through Vercel
   - **Firewall**: Vercel Firewall event logs

   **Note:** To ensure metrics are collected, Datadog recommends enabling **Lambda** logs and **Static** logs. Enabling **Build** logs is recommended if you want to collect build metrics.

4. **Set Log Environment** - Select **Production**, **Preview**, or both. At least one is required.

5. **Enable Vercel Trace Drain for APM** - In the **Traces** section, toggle **Send traces to Datadog** on, then turn on traces for each project you want to trace. While **Send traces to Datadog** is on, at least one project must have traces on. Projects you create in Vercel later don't send traces until you turn them on here.

   If the **Traces** section shows a single sampling rate and environment setting instead of a project list, Datadog doesn't have permission to read your Vercel projects. Do one of the following:
   - To configure traces per project, accept the updated Datadog integration permissions that Vercel sends to your email, then return to this page.
   - To apply one setting to all projects, set the sampling rate and environments. **Note**: Saving all-project settings replaces any per-project trace settings.

   To change sampling rates or environments for individual projects, see [Configure per-project trace settings](#configure-per-project-trace-settings).

6. Select **Add Integration**. Datadog automatically sets the `DD_API_KEY` and `DD_SITE` environment variables on your selected Vercel project(s) so they can report telemetry to Datadog without additional configuration. **Note:** Your Vercel project(s) may need to be redeployed for these environment variables to take effect. The **Vercel Integration Setup** status page opens and confirms that data is flowing into Datadog. From there you can navigate to the Vercel Monitoring summary, the out-of-the-box dashboard, the Log Explorer, the Trace Explorer, and Real User Monitoring.

**Note:** Vercel Log Drains and Trace Drains are billed by Vercel. See the Vercel documentation for [Log Drains][10] and [Trace Drains][13].

### Configure per-project trace settings

By default, each project with traces on uses 100% sampling for both **Production** and **Preview** environments. To change a project's settings:

1. On the **Configure Vercel for Serverless** page, in the **Traces** section, find the project. Search by name or filter the table by trace status.
2. Select the pencil icon on the project's row.
3. In the side panel, set the **Trace sampling rate** (1-100%) and the **Environments** (**Production**, **Preview**, or both; at least one is required).
4. Select **Apply**.

To change several projects at once, select their checkboxes, then select **Turn on traces**, **Turn off traces**, or **Edit settings**. In **Edit settings**, any field you leave unchanged keeps each project's current value.

## Data Collected

### Metrics

See [metadata.csv][11] for a list of metrics provided by this integration.

### Service Checks

The Vercel integration does not include any service checks.

### Events

The Vercel integration does not include any events.

### Logs

The Vercel integration collects logs from your Vercel Project using Vercel's [Log Drains][10] feature.

### Traces

The Vercel integration collects traces from your Vercel Project using Vercel's [Trace Drains][13] feature.

### Error Tracking

The integration's log pipeline prepares Vercel Function logs for [Error Tracking][15] from logs alone, with no code changes and no traces required:

- Node.js stack traces in function logs (for example, `console.error(err)`, an uncaught exception, an unhandled promise rejection, or an error logged by a logger such as winston) are parsed into `error.stack`, `error.kind`, and `error.message`. Custom error classes keep their class name as `error.kind`.
- [pino][16] error and fatal logs are mapped from `err` to `error.kind`, `error.message`, and `error.stack`.
- `console.error` output without a stack trace gets `error.kind:console.error`, with the log message as `error.message`. Node.js process warnings and `console.trace` are not included.
- Exception lines from other runtimes with a dotted name, such as `psycopg2.OperationalError: ...` or `java.lang.IllegalStateException: ...`, keep that name as `error.kind`. Other non-JavaScript output (Python tracebacks, logging records, Go panics) is excluded on a best-effort basis.
- Vercel Function crashes (`Node.js process exited with exit status ...`) get `error.kind:FunctionCrash`.
- These logs get the `error` status, even when the request returned a non-5xx status code. Warnings, including `console.warn(err)`, stay warnings.

Issues are grouped by service (the Vercel project name), error kind, message, and stack trace. To group errors differently, set an `error.fingerprint` attribute in a pipeline of your own. Error Tracking for logs must be enabled in your organization.

**Note**: Starting November 2026, Vercel Function logs with a stack trace, `console.error` output, or a crash get the `error` status even when the request returned a non-5xx status code. Log searches, monitors, and dashboards that filter on `status:error`, and the `vercel.functions.errors` metric, can show higher counts than before.

## Troubleshooting

If you are using the [Vercel OpenTelemetry SDK][12], the `serviceName` specified in `registerOTel` block of your initializer must match the Vercel Project name. This enables traces to appear in Datadog with the appropriate logs and metrics.

Need help? Contact [Datadog support][8].

## Further Reading

{{< partial name="whats-next/whats-next.html" >}}

[1]: https://raw.githubusercontent.com/DataDog/integrations-extras/master/vercel/images/logo-full-black.png
[2]: https://vercel.com/
[3]: https://vercel.com/docs/edge-network/overview
[4]: https://vercel.com/docs/serverless-functions/introduction
[5]: https://docs.datadoghq.com/logs/
[6]: https://docs.datadoghq.com/synthetics/
[7]: https://vercel.com/marketplace/datadog
[8]: https://docs.datadoghq.com/help/
[9]: https://vercel.com/docs/functions
[10]: https://vercel.com/docs/drains/reference/logs
[11]: https://github.com/DataDog/integrations-extras/blob/master/vercel/metadata.csv
[12]: https://vercel.com/docs/tracing/instrumentation
[13]: https://vercel.com/docs/drains/reference/traces
[14]: https://docs.datadoghq.com/tracing/
[15]: https://docs.datadoghq.com/error_tracking/backend/logs/
[16]: https://getpino.io/
