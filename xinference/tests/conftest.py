import os

import pytest

from datadog_checks.dev import docker_run, get_docker_hostname
from datadog_checks.dev.conditions import CheckEndpoints
from datadog_checks.xinference import XinferenceCheck

from .common import HERE

BASE_URL = f"http://{get_docker_hostname()}:9997"
SUPERVISOR_URL = f"{BASE_URL}/supervisor.txt"
WORKER_URL = f"{BASE_URL}/worker.txt"


@pytest.fixture(scope='session')
def dd_environment():
    compose_file = os.path.join(HERE, 'docker', 'docker-compose.yaml')
    conditions = [
        CheckEndpoints([SUPERVISOR_URL, WORKER_URL], attempts=120, wait=2),
    ]
    with docker_run(compose_file, conditions=conditions):
        instances = {
            'instances': [
                {'openmetrics_endpoint': SUPERVISOR_URL},
                {'openmetrics_endpoint': WORKER_URL},
            ]
        }
        yield instances


@pytest.fixture
def instance():
    return {
        'openmetrics_endpoint': SUPERVISOR_URL,
    }


@pytest.fixture
def check(instance):
    return XinferenceCheck('xinference', {}, [instance])
