from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
import time
from backend.utils.logger import CustomLogger

class LoggingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.logger = CustomLogger()

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        start_time = time.time()
        
        try:
            response = await call_next(request)
            duration = time.time() - start_time
            
            # Log the request
            self.logger.log_request(request, response, duration)
            
            return response
            
        except Exception as e:
            duration = time.time() - start_time
            
            # Log the error
            self.logger.log_error(e, request)
            
            # Re-raise the exception
            raise
