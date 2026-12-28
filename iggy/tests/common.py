import csv
import os

from datadog_checks.dev import get_docker_hostname, get_here

HERE = get_here()
BASE_URL = f'http://{get_docker_hostname()}:3000'
METRICS_URL = f'{BASE_URL}/metrics'

# The server sends these only after the event they count has happened, so a healthy server has none.
EVENT_ONLY_METRICS = {
    'iggy.frame_drops.count',
    'iggy.partition_frames_incarnation_mismatch.count',
}


def get_fixture_path(filename):
    return os.path.join(HERE, 'fixtures', filename)


def get_expected_metrics():
    with open(os.path.join(os.path.dirname(HERE), 'metadata.csv')) as f:
        return {row['metric_name'] for row in csv.DictReader(f)}
