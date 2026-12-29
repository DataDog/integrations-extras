# (C) Datadog, Inc. 2026-present
# All rights reserved
# Licensed under a 3-clause BSD style license (see LICENSE)

METRIC_MAP = {
    # Cluster / container (tags: cache_manager, node)
    'vendor_cluster_size': 'cluster.size',
    'vendor_number_of_running_caches': 'caches.running',
    'vendor_number_of_created_caches': 'caches.created',
    'vendor_local_container_stats_memory_used': 'memory.used',
    'vendor_local_container_stats_memory_max': 'memory.max',
    'vendor_local_container_stats_memory_available': 'memory.available',
    'vendor_local_container_stats_memory_total': 'memory.total',
    'vendor_cache_container_stats_data_memory_used': 'cache.container.data.memory.used',
    # Caches (tags: cache, cache_manager, node)
    'vendor_statistics_number_of_entries': 'cache.entries',
    'vendor_statistics_number_of_entries_in_memory': 'cache.entries.in_memory',
    'vendor_statistics_hits': 'cache.hits',
    'vendor_statistics_misses': 'cache.misses',
    'vendor_statistics_stores': 'cache.stores',
    'vendor_statistics_evictions': 'cache.evictions',
    'vendor_statistics_hit_ratio': 'cache.hit_ratio',
    'vendor_statistics_remove_hits': 'cache.remove.hits',
    'vendor_statistics_remove_misses': 'cache.remove.misses',
    'vendor_passivation_passivations': 'cache.passivations',
    'vendor_statistics_data_memory_used': 'cache.data.memory.used',
    'vendor_statistics_off_heap_memory_used': 'cache.offheap.memory.used',
    'vendor_lock_manager_number_of_locks_available': 'locks.available',
    'vendor_lock_manager_number_of_locks_held': 'locks.held',
    # Transações de cache (tag: cache)
    'vendor_transactions_commits': 'transactions.commits',
    'vendor_transactions_prepares': 'transactions.prepares',
    'vendor_transactions_rollbacks': 'transactions.rollbacks',
    # Pool JDBC (tag: datasource)
    'agroal_active_count': 'db.connections.active',
    'agroal_available_count': 'db.connections.available',
    'agroal_awaiting_count': 'db.connections.awaiting',
    'agroal_max_used_count': 'db.connections.max_used',
    'agroal_leak_detection_count_total': 'db.connections.leaked',
    # HTTP (tags: method, outcome, status, uri)
    'http_server_active_requests': 'http.server.active_requests',
    'http_server_connections_seconds_max': 'http.server.connections.duration.seconds.max',
    'http_server_requests_seconds_count': 'http.server.requests.count',
    'http_server_requests_seconds_sum': 'http.server.requests.duration.seconds',
    'http_server_requests_seconds_max': 'http.server.requests.duration.seconds.max',
    'http_server_bytes_read': 'http.server.traffic.bytes_read',
    'http_server_bytes_written': 'http.server.traffic.bytes_written',
    'worker_pool_active': 'worker_pool.active',
    'worker_pool_queue_size': 'worker_pool.queue_size',
    'worker_pool_rejected_total': 'worker_pool.rejected',
}
