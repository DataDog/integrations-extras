# Firefly

## Overview

Firefly is a Cloud Resilience Platform that helps teams recover from cyberattacks, outages, and AI agent errors. Firefly discovers your cloud and SaaS footprint, including Datadog, backs up its configuration, and uses Infrastructure-as-Code (IaC) to bring it back.

When monitors, dashboards, or other Datadog resources are deleted or changed by mistake, you lose visibility when you need it most. With this integration, Firefly protects your Datadog configuration alongside the rest of your cloud.

### Configuration backup

Take scheduled snapshots of your Datadog configuration and keep a history of recovery points.

### Point-in-time restore

Restore Datadog resources, such as monitors and dashboards, to a previous point in time, including resources that have since been deleted. The same approach covers your other SaaS and cloud providers, so you can recover your observability together with the infrastructure it monitors.

**Note**: API keys, application keys, and secret values are not restored.

### Workflows

Run Terraform and OpenTofu plans and applies for your infrastructure and recovery code with Firefly Workflows. Each run shows the planned changes, policy violations, cost estimate, and tag coverage, so you can review a recovery before you apply it.

### Full inventory

Search all of your Datadog assets alongside your other cloud and SaaS assets, such as AWS, Azure, Google Cloud, Kubernetes, and Okta, and see which ones are managed as code.

### Automatic codification

Turn existing Datadog assets into Terraform, OpenTofu, Pulumi, or Crossplane code so they are versioned, reviewable, and repeatable.

### Drift and policy violations

Detect differences between your Infrastructure-as-Code and your actual configuration, and use policies to find misconfigurations across your cloud that put your resilience at risk.

## Setup

### Configure the Firefly - Datadog integration

1. In Datadog, create a new [application key][1] and a new [API key][2].
2. In Firefly, go to **Settings > Integrations**, click **Add New**, and select **Datadog**.
3. Enter a nickname for the integration.
4. Paste the application key and the API key into their fields.
5. Select your Datadog site and click **Next**.
6. Click **Done**.

It can take up to one hour for your Datadog resources to appear in the Firefly inventory.

### Back up your Datadog configuration

After your Datadog resources appear in the inventory, go to **Applications** in Firefly and create an application for your Datadog integration. For details, see the [Firefly backup and disaster recovery documentation][3].

## Support

Need help? Email [help@firefly.ai][4] or use the in-app chat.

[1]: https://app.datadoghq.com/organization-settings/application-keys
[2]: https://app.datadoghq.com/organization-settings/api-keys
[3]: https://docs.firefly.ai/key-features/backup-and-dr
[4]: mailto:help@firefly.ai
