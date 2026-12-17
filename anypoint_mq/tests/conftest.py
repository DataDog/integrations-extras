# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)
import os
from typing import Any, Callable, Iterator

import pytest

from datadog_checks.base.types import InstanceType
from datadog_checks.dev import get_here

HERE = get_here()

# The exporter's Prometheus endpoint. For unit tests this is never contacted;
# responses are served from tests/fixtures/metrics.txt.
MOCKED_ENDPOINT = 'http://anypoint-mq-exporter:9101/actuator/prometheus'


@pytest.fixture
def instance() -> InstanceType:
    return {'openmetrics_endpoint': MOCKED_ENDPOINT}


@pytest.fixture
def mock_metrics(mock_http_response: Callable[..., Any]) -> None:
    """Serve a real capture of the exporter's /actuator/prometheus output.

    The fixture was taken from a live Anypoint organisation and then
    anonymised: the organisation name and every queue and exchange name were
    replaced with generic values. Structure, tags, metric types and the
    Micrometer naming quirks are untouched, so the fixture still exercises
    exactly what the Agent will encounter in the field.
    """
    mock_http_response(file_path=os.path.join(HERE, 'fixtures', 'metrics.txt'))


@pytest.fixture
def mock_metrics_queue_size(mock_http_response: Callable[..., Any]) -> None:
    """Serve a payload that includes anypoint_mq_queue_size_bytes.

    The exporter only emits that gauge when the statistics API returns a queue
    size, which it does not for an empty queue, so the main capture has no such
    series. This companion fixture covers the mapping.
    """
    mock_http_response(file_path=os.path.join(HERE, 'fixtures', 'metrics_queue_size.txt'))


@pytest.fixture(scope='session')
def dd_environment() -> Iterator[Any]:
    # End-to-end runs need a reachable exporter. Point E2E_OPENMETRICS_ENDPOINT
    # at one; otherwise the e2e test is skipped.
    endpoint = os.environ.get('E2E_OPENMETRICS_ENDPOINT')
    if not endpoint:
        yield
        return
    yield {'instances': [{'openmetrics_endpoint': endpoint}]}
