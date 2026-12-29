import os

HERE = os.path.dirname(os.path.abspath(__file__))

EXPECTED_METRICS = {
    'keycloak_metrics.cache.container.data.memory.used',
    'keycloak_metrics.cache.data.memory.used',
    'keycloak_metrics.cache.entries',
    'keycloak_metrics.cache.entries.in_memory',
    'keycloak_metrics.cache.evictions',
    'keycloak_metrics.cache.hit_ratio',
    'keycloak_metrics.cache.hits',
    'keycloak_metrics.cache.misses',
    'keycloak_metrics.cache.offheap.memory.used',
    'keycloak_metrics.cache.passivations',
    'keycloak_metrics.cache.remove.hits',
    'keycloak_metrics.cache.remove.misses',
    'keycloak_metrics.cache.stores',
    'keycloak_metrics.caches.created',
    'keycloak_metrics.caches.running',
    'keycloak_metrics.cluster.size',
    'keycloak_metrics.db.connections.active',
    'keycloak_metrics.db.connections.available',
    'keycloak_metrics.db.connections.awaiting',
    'keycloak_metrics.db.connections.max_used',
    'keycloak_metrics.http.server.active_requests',
    'keycloak_metrics.http.server.connections.duration.seconds.max',
    'keycloak_metrics.http.server.traffic.bytes_read.count',
    'keycloak_metrics.http.server.traffic.bytes_read.sum',
    'keycloak_metrics.http.server.traffic.bytes_written.count',
    'keycloak_metrics.http.server.traffic.bytes_written.sum',
    'keycloak_metrics.locks.available',
    'keycloak_metrics.locks.held',
    'keycloak_metrics.memory.available',
    'keycloak_metrics.memory.max',
    'keycloak_metrics.memory.total',
    'keycloak_metrics.memory.used',
    'keycloak_metrics.transactions.commits',
    'keycloak_metrics.transactions.prepares',
    'keycloak_metrics.transactions.rollbacks',
    'keycloak_metrics.http.server.requests.duration.seconds.max',
    'keycloak_metrics.worker_pool.active',
    'keycloak_metrics.worker_pool.queue_size',
}


MOCKED_INSTANCE = {'openmetrics_endpoint': 'http://localhost:9000/metrics'}

BAD_HOSTNAME_INSTANCE = {'openmetrics_endpoint': 'http://invalid-hostname:9000/metrics'}


def get_fixture_path(filename):
    return os.path.join(HERE, 'fixtures', filename)
