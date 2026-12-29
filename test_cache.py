from cache.redis_cache import (
    set_cached_result,
    get_cached_result,
    check_redis_connection
)

question = "Show all customers."
sample_result = '{"success": true, "message": "Cache working"}'

print("Redis connected:", check_redis_connection())

set_cached_result(question, sample_result)

cached_result = get_cached_result(question)

print("Cached result:", cached_result)

assert cached_result == sample_result

print("SUCCESS: QueryMind Redis caching test passed!")