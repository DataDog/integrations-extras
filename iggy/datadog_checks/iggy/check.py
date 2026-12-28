from datadog_checks.base import OpenMetricsBaseCheckV2

from .metrics import construct_metrics_config


class IggyCheck(OpenMetricsBaseCheckV2):
    __NAMESPACE__ = 'iggy'
    DEFAULT_METRIC_LIMIT = 0

    def get_default_config(self):
        return {
            'metrics': [construct_metrics_config()],
        }
