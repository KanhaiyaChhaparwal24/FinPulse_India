import logging
from datetime import datetime
from pathlib import Path
import json
from typing import Any, Dict, Optional
from fastapi import Request, Response
import sys
import traceback

class CustomLogger:
    def __init__(self):
        # Create logs directory if it doesn't exist
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)

        # Set up application logger
        self.app_logger = logging.getLogger("finpulse")
        self.app_logger.setLevel(logging.INFO)

        # File handler for general logs
        general_handler = logging.FileHandler(self.logs_dir / "app.log")
        general_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        self.app_logger.addHandler(general_handler)

        # File handler for errors
        error_handler = logging.FileHandler(self.logs_dir / "error.log")
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        self.app_logger.addHandler(error_handler)

        # Set up request logger
        self.request_logger = logging.getLogger("finpulse.requests")
        self.request_logger.setLevel(logging.INFO)
        request_handler = logging.FileHandler(self.logs_dir / "requests.log")
        request_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(message)s')
        )
        self.request_logger.addHandler(request_handler)

    def log_request(self, request: Request, response: Response, duration: float):
        """Log HTTP request details"""
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "method": request.method,
            "url": str(request.url),
            "client_ip": request.client.host,
            "status_code": response.status_code,
            "duration_ms": round(duration * 1000, 2),
            "user_agent": request.headers.get("user-agent"),
        }
        self.request_logger.info(json.dumps(log_data))

    def log_error(self, error: Exception, request: Optional[Request] = None, context: Dict[str, Any] = None):
        """Log error details with context"""
        error_data = {
            "timestamp": datetime.now().isoformat(),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "traceback": traceback.format_exc(),
        }

        if request:
            error_data.update({
                "method": request.method,
                "url": str(request.url),
                "client_ip": request.client.host,
                "user_agent": request.headers.get("user-agent"),
            })

        if context:
            error_data["context"] = context

        self.app_logger.error(json.dumps(error_data))

    def log_info(self, message: str, context: Dict[str, Any] = None):
        """Log informational messages with context"""
        if context:
            message = f"{message} | Context: {json.dumps(context)}"
        self.app_logger.info(message)

    def log_warning(self, message: str, context: Dict[str, Any] = None):
        """Log warning messages with context"""
        if context:
            message = f"{message} | Context: {json.dumps(context)}"
        self.app_logger.warning(message)

    def log_critical(self, message: str, context: Dict[str, Any] = None):
        """Log critical messages with context"""
        if context:
            message = f"{message} | Context: {json.dumps(context)}"
        self.app_logger.critical(message)
