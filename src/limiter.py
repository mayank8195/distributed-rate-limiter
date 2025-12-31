import time
from src.redis_client import redis_client

class RateLimiter:
    def __init__(self, rate: float, capacity: int):
        """
        :param rate: Number of tokens added per second.
        :param capacity: maximum tokens the bucket can hold
        """
        self.rate = rate
        self.capacity = capacity

    def _get_keys(self, user_id: str):
        return f"limiter:{user_id}:t", f"limiter:{user_id}:ts"

    def is_allowed(self, user_id: str) -> bool:
        tokens_key, ts_key = self._get_keys(user_id)
        current_time = time.time()

        # 1. fetch current state from Java Mini-redis
        # Using simple GETs since the clone supports them
        raw_tokens = redis_client.get(tokens_key)
        raw_ts = redis_client.get(ts_key)

        if raw_tokens is None or raw_ts is None:
            # first time user: initializing with (capacity - 1)
            # we subtract 1 because this current request counts as a consumption
            redis_client.set(tokens_key, self.capacity - 1)
            redis_client.set(ts_key, current_time)
            return True

        # 2. lazy refill logic
        last_tokens = float(raw_tokens)
        last_ts = float(raw_ts)

        time_passed = current_time - last_ts
        refilled_tokens = time_passed * self.rate

        # calculate new balance (capped at capacity)
        new_balance = min(self.capacity, last_tokens + refilled_tokens)

        # 3. Decision
        if new_balance >= 1:
            # Allow request and update Java store
            # Use DECR or SET to update the state
            redis_client.set(tokens_key, new_balance - 1)
            redis_client.set(ts_key, current_time)
            return True

        return False