import logging
import time

logger = logging.getLogger("portfolio.requests")


class RequestLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.perf_counter()
        response = self.get_response(request)
        elapsed = (time.perf_counter() - started) * 1000
        response["X-Response-Time"] = f"{elapsed:.2f}ms"
        logger.info(
            "%s %s -> %s (%.2f ms)",
            request.method, request.path, response.status_code, elapsed,
        )
        return response
