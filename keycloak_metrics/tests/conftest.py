import os
from unittest import mock

import pytest

from datadog_checks.dev import docker_run, get_docker_hostname, get_here
from datadog_checks.dev.conditions import CheckEndpoints
from datadog_checks.keycloak_metrics import KeycloakMetricsCheck

from .common import get_fixture_path

HERE = get_here()
PORT = 9000
INSTANCE_URL = f'http://{get_docker_hostname()}:{PORT}/metrics'


@pytest.fixture(scope='session')
def dd_environment():
    compose_file = os.path.join(HERE, 'docker', 'docker-compose.yaml')
    conditions = [CheckEndpoints(INSTANCE_URL, attempts=60, wait=2)]
    with docker_run(compose_file, env_vars={'PORT': str(PORT)}, conditions=conditions):
        yield {'instances': [{'openmetrics_endpoint': INSTANCE_URL}]}


@pytest.fixture
def instance():
    return {'openmetrics_endpoint': INSTANCE_URL}


@pytest.fixture
def check(instance):
    return KeycloakMetricsCheck('keycloak_metrics', {}, [instance])


@pytest.fixture()
def mock_metrics():
    fixture_file = get_fixture_path('metrics.txt')
    try:
        with open(fixture_file) as f:
            content = f.read()
    except FileNotFoundError:
        pytest.fail(f'Metrics fixture file not found: {fixture_file}')

    with mock.patch(
        'requests.Session.get',
        return_value=mock.MagicMock(
            status_code=200,
            iter_lines=lambda **kwargs: content.split('\n'),
            headers={'Content-Type': 'text/plain'},
            close=lambda: None,
        ),
    ):
        yield
