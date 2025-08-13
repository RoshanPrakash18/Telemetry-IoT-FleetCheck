from prometheus_client import Counter, Histogram
from prometheus_client.openmetrics.exposition import generate_latest
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import time

# Define metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total number of HTTP requests',
    ['method', 'path', 'status']
)

http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'path']
)

class PrometheusMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        method = request.method
        path = request.url.path

        if path == "/metrics":
            # Return metrics when /metrics endpoint is called
            return Response(
                generate_latest(),
                media_type="text/plain"
            )

        # Start timer
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Stop timer and observe duration
        duration = time.time() - start_time
        
        # Record metrics
        http_requests_total.labels(
            method=method,
            path=path,
            status=response.status_code
        ).inc()
        
        http_request_duration_seconds.labels(
            method=method,
            path=path
        ).observe(duration)
        
        return response
