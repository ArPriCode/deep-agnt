def call_with_retry(fn, max_attempts=3, base_delay=1.0):
    for attempt in range(max_attempts):
        try:
            return fn()
        except (RateLimitError, TimeoutError, ServerError):
            if attempt == max_attempts - 1:
                raise
            sleep(base_delay * (2 ** attempt))
