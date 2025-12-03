import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from contextvars import ContextVar

# Thread-safe context variable
correlation_id_ctx = ContextVar("correlation_id", default=None)

class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Extract from header (if coming from upstream) or generate new
        corr_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        correlation_id_ctx.set(corr_id)
        
        response = await call_next(request)
        
        # Return in response header for debugging
        response.headers["X-Correlation-ID"] = corr_id
        return response