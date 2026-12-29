# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)

from datadog_checks.base import OpenMetricsBaseCheckV2
from datadog_checks.keycloak_metrics.metrics import METRIC_MAP

from .config_models import ConfigMixin


class KeycloakMetricsCheck(OpenMetricsBaseCheckV2, ConfigMixin):
    __NAMESPACE__ = 'keycloak_metrics'

    DEFAULT_METRIC_LIMIT = 0

    def get_default_config(self):
        return {'metrics': [METRIC_MAP]}
