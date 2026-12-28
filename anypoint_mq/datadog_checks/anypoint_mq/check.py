# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)

from datadog_checks.base import OpenMetricsBaseCheckV2

from .config_models import ConfigMixin
from .metrics import METRIC_MAP


class AnypointMqCheck(OpenMetricsBaseCheckV2, ConfigMixin):
    """Collect MuleSoft Anypoint MQ queue and exchange telemetry.

    Data is scraped from the Anypoint MQ Prometheus Exporter, which runs
    inside the customer's network and polls the Anypoint MQ APIs.
    """

    __NAMESPACE__ = 'anypoint_mq'

    DEFAULT_METRIC_LIMIT = 0

    def get_default_config(self):
        return {'metrics': [METRIC_MAP]}
