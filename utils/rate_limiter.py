import time
from collections import defaultdict
from threading import Lock

class RateLimiter:
    def __init__(self, max_requests=10, window_seconds=60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.buckets = {}
        self.lock = Lock()

    def is_allowed(self, key):
        now = time.time()
        with self.lock:
            if key not in self.buckets or now - self.buckets[key]['start'] >= self.window_seconds:
                self.buckets[key] = {'start': now, 'count': 1}
                return True
            bucket = self.buckets[key]
            bucket['count'] += 1
            return bucket['count'] <= self.max_requests
