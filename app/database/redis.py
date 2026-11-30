from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry

from app.core.config import REDIS_HOST, REDIS_PASSWORD, REDIS_PORT, REDIS_USERNAME


redis_client = Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    username=REDIS_USERNAME,
    password=REDIS_PASSWORD,
    retry=Retry(NoBackoff(), 0),
)
