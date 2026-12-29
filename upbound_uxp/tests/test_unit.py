import json
import os
from unittest import mock

import pytest

from datadog_checks.base.stubs.http import FakeHTTPClient, FakeHTTPResponse
from datadog_checks.base.utils import kube_client
from datadog_checks.upbound_uxp import UpboundUxpCheck

FIXTURE = os.path.join(os.path.dirname(__file__), 'docker', 'fixtures', 'metrics')
INSTANCE_TAGS = ['team:platform', 'kube_cluster_name:test-cluster']


def _instance():
    return {
        'uxp_hosts': ['localhost'],
        'uxp_port': '8080',
        'uxp_url': '/metrics',
        'metrics_default': 'max',
        'tags': list(INSTANCE_TAGS),
    }


def _run(dd_run_check, payload, instance=None):
    check = UpboundUxpCheck('upbound_uxp', {}, [instance or _instance()])
    with mock.patch('datadog_checks.upbound_uxp.check.requests.get', return_value=mock.MagicMock(text=payload)):
        dd_run_check(check)
    return check


def _fixture():
    with open(FIXTURE) as f:
        return f.read()


def _types(aggregator, name):
    return {m.type for m in aggregator.metrics(name)}


@pytest.mark.unit
@pytest.mark.parametrize(('in_cluster', 'status'), [(True, 200), (False, 200), (True, 403)])
def test_pod_discovery(in_cluster, status, dd_run_check, aggregator, monkeypatch, mocker, tmp_path):
    server = 'https://127.0.0.1:1'
    monkeypatch.setenv('HOME', str(tmp_path))
    if in_cluster:
        monkeypatch.setenv('KUBERNETES_SERVICE_HOST', '127.0.0.1')
        monkeypatch.setenv('KUBERNETES_SERVICE_PORT', '1')
        monkeypatch.setattr(kube_client, 'SERVICE_ACCOUNT_DIR', tmp_path)
        (tmp_path / 'ca.crt').write_text('test-ca')
        (tmp_path / 'token').write_text('service-account-token')
        token = 'service-account-token'
    else:
        monkeypatch.delenv('KUBERNETES_SERVICE_HOST', raising=False)
        monkeypatch.delenv('KUBERNETES_SERVICE_PORT', raising=False)
        token = 'kubeconfig-token'
        (tmp_path / 'uxp.kubeconfig').write_text(
            json.dumps(
                {
                    'current-context': 'local',
                    'contexts': [{'name': 'local', 'context': {'cluster': 'local', 'user': 'reader'}}],
                    'clusters': [{'name': 'local', 'cluster': {'server': server}}],
                    'users': [{'name': 'reader', 'user': {'token': token}}],
                }
            )
        )

    url = f'{server}/api/v1/namespaces/custom-system/pods'
    pod = {
        'metadata': {
            'name': 'provider-test',
            'annotations': {
                'ad.datadoghq.com/uxp.provider-test.instances': '[{"metrics":[{"test_metric":"pod_metric"}]}]'
            },
        },
        'status': {'podIP': '192.0.2.10'},
    }
    fake_http = FakeHTTPClient()
    mocker.patch.object(kube_client, 'create_http_client', return_value=fake_http)
    fake_http.register_response('GET', url, FakeHTTPResponse(status_code=status, json_result={'items': [pod]}))
    scrape = mocker.patch(
        'datadog_checks.upbound_uxp.check.requests.get',
        return_value=mock.Mock(text='# TYPE test_metric gauge\ntest_metric 5\n'),
    )
    port_forward = mocker.patch('datadog_checks.upbound_uxp.check.subprocess.Popen')
    port_forward.return_value.stdout.readline.return_value = 'Forwarding'
    instance = {
        **_instance(),
        'uxp_hosts': [],
        'namespace': 'custom-system',
        'metrics_default': 'none',
        'metrics_ignore_pod_annotations': False,
    }
    check = UpboundUxpCheck('upbound_uxp', {}, [instance])

    if status == 403:
        with pytest.raises(Exception, match='HTTP 403'):
            dd_run_check(check, extract_message=True)
        scrape.assert_not_called()
        port_forward.assert_not_called()
    else:
        dd_run_check(check)
        if in_cluster:
            scrape.assert_called_once_with('http://192.0.2.10:8080/metrics', timeout=200)
            port_forward.assert_not_called()
        else:
            scrape.assert_called_once_with('http://localhost:8080/metrics', timeout=200)
            port_forward.assert_called_once()
            expected_target = (
                f'--kubeconfig {tmp_path}/uxp.kubeconfig -n custom-system port-forward pods/provider-test '
            )
            assert expected_target in port_forward.call_args.args[0]
        aggregator.assert_metric('uxp.pod_metric', value=5, tags=[*INSTANCE_TAGS, 'pod:provider-test'])

    (request,) = fake_http.requests
    assert request.url == url
    assert request.options['headers']['Authorization'] == f'Bearer {token}'
    assert request.options['timeout'] is None
    aggregator.assert_service_check('uxp.can_connect', UpboundUxpCheck.OK, tags=INSTANCE_TAGS)


@pytest.mark.unit
@pytest.mark.parametrize(
    ('home_set', 'error'), [(False, 'HOME is not set'), (True, 'Kubernetes kubeconfig does not set current-context')]
)
def test_pod_discovery_requires_kubeconfig(home_set, error, dd_run_check, aggregator, monkeypatch, mocker, tmp_path):
    monkeypatch.delenv('KUBERNETES_SERVICE_HOST', raising=False)
    monkeypatch.delenv('KUBERNETES_SERVICE_PORT', raising=False)
    if home_set:
        monkeypatch.setenv('HOME', str(tmp_path))
    else:
        monkeypatch.delenv('HOME', raising=False)
    http = FakeHTTPClient()
    mocker.patch.object(kube_client, 'create_http_client', return_value=http)
    check = UpboundUxpCheck('upbound_uxp', {}, [{**_instance(), 'uxp_hosts': []}])

    with pytest.raises(Exception, match=error):
        dd_run_check(check, extract_message=True)

    assert not http.requests
    aggregator.assert_service_check('uxp.can_connect', UpboundUxpCheck.CRITICAL, tags=INSTANCE_TAGS)


@pytest.mark.unit
def test_instance_tags_on_metrics(dd_run_check, aggregator):
    _run(dd_run_check, _fixture())

    for name in ('uxp.go_goroutines', 'uxp.controller_runtime_reconcile_total'):
        submissions = aggregator.metrics(name)
        assert submissions, name
        for m in submissions:
            for tag in INSTANCE_TAGS:
                assert tag in m.tags, (name, m.tags)


@pytest.mark.unit
def test_instance_tags_on_service_check(dd_run_check, aggregator):
    _run(dd_run_check, _fixture())

    aggregator.assert_service_check('uxp.can_connect', UpboundUxpCheck.OK, tags=INSTANCE_TAGS)


@pytest.mark.unit
def test_no_instance_tags(dd_run_check, aggregator):
    instance = _instance()
    del instance['tags']
    _run(dd_run_check, _fixture(), instance)

    for m in aggregator.metrics('uxp.go_goroutines'):
        assert not any(t.startswith('team:') for t in m.tags)


@pytest.mark.unit
def test_counters_are_monotonic_counts(dd_run_check, aggregator):
    _run(dd_run_check, _fixture())

    # Counters
    assert _types(aggregator, 'uxp.controller_runtime_reconcile_total') == {aggregator.MONOTONIC_COUNT}
    assert _types(aggregator, 'uxp.workqueue_adds_total') == {aggregator.MONOTONIC_COUNT}
    # Histogram _sum and _count are cumulative
    assert _types(aggregator, 'uxp.workqueue_work_duration_seconds_sum') == {aggregator.MONOTONIC_COUNT}
    assert _types(aggregator, 'uxp.workqueue_work_duration_seconds_count') == {aggregator.MONOTONIC_COUNT}
    # Summary _sum and _count are cumulative
    assert _types(aggregator, 'uxp.go_gc_duration_seconds_sum') == {aggregator.MONOTONIC_COUNT}
    assert _types(aggregator, 'uxp.go_gc_duration_seconds_count') == {aggregator.MONOTONIC_COUNT}


@pytest.mark.unit
def test_gauges_buckets_and_quantiles_are_gauges(dd_run_check, aggregator):
    _run(dd_run_check, _fixture())

    assert _types(aggregator, 'uxp.go_goroutines') == {aggregator.GAUGE}
    assert _types(aggregator, 'uxp.workqueue_work_duration_seconds_bucket') == {aggregator.GAUGE}
    # Summary quantiles were previously submitted as counts
    assert _types(aggregator, 'uxp.go_gc_duration_seconds') == {aggregator.GAUGE}


@pytest.mark.unit
def test_gauge_named_count_stays_gauge(dd_run_check, aggregator):
    payload = '# HELP uxp_test_items_count Number of items\n# TYPE uxp_test_items_count gauge\nuxp_test_items_count 5\n'
    _run(dd_run_check, payload)

    aggregator.assert_metric('uxp.uxp_test_items_count', value=5, metric_type=aggregator.GAUGE)


@pytest.mark.unit
@pytest.mark.parametrize(
    'family_type, sample_name, expected',
    [
        ('counter', 'foo_total', 'monotonic_count'),
        ('gauge', 'foo_count', 'gauge'),
        ('histogram', 'foo_bucket', 'gauge'),
        ('histogram', 'foo_sum', 'monotonic_count'),
        ('histogram', 'foo_count', 'monotonic_count'),
        ('summary', 'foo', 'gauge'),
        ('summary', 'foo_sum', 'monotonic_count'),
        ('untyped', 'foo_total', 'monotonic_count'),
        ('', 'foo_bucket', 'gauge'),
        ('untyped', 'foo', None),
    ],
)
def test_submission_type(family_type, sample_name, expected):
    assert UpboundUxpCheck._submission_type(family_type, sample_name) == expected


@pytest.mark.unit
def test_instance_tags_on_heartbeat(dd_run_check, aggregator):
    _run(dd_run_check, _fixture())

    submissions = aggregator.metrics('uxp.datadog_agent_checks')
    assert submissions
    for m in submissions:
        for tag in INSTANCE_TAGS:
            assert tag in m.tags, m.tags
