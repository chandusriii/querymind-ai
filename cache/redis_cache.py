import os
import hashlib
import redis
from dotenv import load_dotenv

load_dotenv()

CACHE_TTL = int(os.getenv("REDIS_CACHE_TTL", 3600))

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    db=int(os.getenv("REDIS_DB", 0)),
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)


def generate_cache_key(question: str) -> str:
    normalized_question = " ".join(question.lower().split())

    question_hash = hashlib.sha256(
        normalized_question.encode("utf-8")
    ).hexdigest()

    return f"querymind:query:{question_hash}"


def get_cached_result(question: str):
    try:
        cache_key = generate_cache_key(question)
        return redis_client.get(cache_key)

    except redis.RedisError as error:
        print(f"Redis cache read error: {error}")
        return None


def set_cached_result(question: str, result: str) -> bool:
    try:
        cache_key = generate_cache_key(question)
        redis_client.setex(cache_key, CACHE_TTL, result)
        return True

    except redis.RedisError as error:
        print(f"Redis cache write error: {error}")
        return False


def check_redis_connection() -> bool:
    try:
        return redis_client.ping()

    except redis.RedisError:
        return False