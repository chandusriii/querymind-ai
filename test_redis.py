import os
import redis
from dotenv import load_dotenv

load_dotenv()

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    db=int(os.getenv("REDIS_DB", 0)),
    decode_responses=True
)

try:
    redis_client.ping()
    print("SUCCESS: Redis connected to QueryMind AI!")

    redis_client.set("querymind_test", "Redis caching is working!")
    print(redis_client.get("querymind_test"))

    redis_client.delete("querymind_test")

except redis.RedisError as error:
    print(f"Redis connection failed: {error}")