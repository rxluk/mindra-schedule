from redis import Redis


class RateLimitRepository:
    def __init__(self, redis: Redis):
        self.redis = redis

    def increment(self, key: str, seconds: int) -> int:
        pipeline = self.redis.pipeline()
        pipeline.incr(key)
        pipeline.expire(key, seconds, nx=True)
        count, _ = pipeline.execute()

        return count
