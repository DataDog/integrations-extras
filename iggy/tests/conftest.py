import base64
import os

import pytest
import requests

from datadog_checks.dev import docker_run
from datadog_checks.dev.conditions import CheckEndpoints, WaitFor
from datadog_checks.iggy import IggyCheck

from .common import BASE_URL, HERE, METRICS_URL


def request(method, path, token=None, **kwargs):
    headers = {'Authorization': f'Bearer {token}'} if token else {}
    response = requests.request(method, f'{BASE_URL}{path}', headers=headers, timeout=10, **kwargs)
    response.raise_for_status()
    return response


def login(username, password):
    response = request('POST', '/users/login', json={'username': username, 'password': password})
    return response.json()['access_token']['token']


def create_metrics_token():
    """Create a topic with messages, and a token for a user that may only read the server metrics."""
    root = login('iggy', 'iggy')
    request('POST', '/streams', root, json={'name': 'shop'})
    topic = {'name': 'orders', 'partitions_count': 2, 'options': {'max_topic_size': '10 GiB'}}
    request('POST', '/streams/shop/topics', root, json=topic)
    messages = {
        'partitioning': {'kind': 'partition_id', 'value': base64.b64encode(bytes(4)).decode()},
        'messages': [{'payload': base64.b64encode(b'order').decode()} for _ in range(5)],
    }
    request('POST', '/streams/shop/topics/orders/messages', root, json=messages)

    permissions = dict.fromkeys(
        (
            'manage_servers',
            'manage_users',
            'read_users',
            'manage_streams',
            'read_streams',
            'manage_topics',
            'read_topics',
            'poll_messages',
            'send_messages',
        ),
        False,
    )
    user = {
        'username': 'datadog',
        'password': 'datadog',
        'status': 'active',
        'permissions': {'global': {'read_servers': True, **permissions}},
    }
    request('POST', '/users', root, json=user)
    response = request(
        'POST', '/personal-access-tokens', login('datadog', 'datadog'), json={'name': 'agent', 'expiry': 0}
    )
    return response.json()['token']


@pytest.fixture(scope='session')
def dd_environment():
    compose_file = os.path.join(HERE, 'docker', 'docker-compose.yaml')
    token = {}

    def set_up():
        token['value'] = create_metrics_token()

    conditions = [CheckEndpoints(f'{BASE_URL}/ping', attempts=30, wait=1), WaitFor(set_up, attempts=1)]
    with docker_run(compose_file, conditions=conditions):
        yield {
            'openmetrics_endpoint': METRICS_URL,
            # The end-to-end run stops the environment in a second process, which has no token.
            'extra_headers': {'Authorization': f'Bearer {token.get("value", "")}'},
        }


@pytest.fixture
def instance():
    return {'openmetrics_endpoint': METRICS_URL}


@pytest.fixture
def check(instance):
    return IggyCheck('iggy', {}, [instance])
