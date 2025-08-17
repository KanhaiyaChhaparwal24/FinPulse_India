from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.api.endpoints import market, news, predictions, analytics, discovery, auth, portfolio, watchlist, alert
from backend.database import engine
from backend.models import models
from backend.middleware.logging import LoggingMiddleware
from backend.utils.logger import CustomLogger

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Initialize logger
logger = CustomLogger()

app = FastAPI(title="FinPulse India")

# Allow requests from localhost and all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.log_error(exc, request)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred"}
    )

# Auth routes
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])

# Feature routes
app.include_router(portfolio.router, prefix="/api/v1/portfolio", tags=["Portfolio"])
app.include_router(watchlist.router, prefix="/api/v1/watchlist", tags=["Watchlist"])
app.include_router(alert.router, prefix="/api/v1/alert", tags=["Alert"])
app.include_router(market.router, prefix="/api/v1/market", tags=["Market"])
app.include_router(news.router, prefix="/api/v1/news", tags=["News"])
app.include_router(predictions.router, prefix="/api/v1/predictions", tags=["Predictions"])
app.include_router(predictions.router, prefix="/api/v1/ml", tags=["ML"])  # Add ML endpoints
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(discovery.router, prefix="/api/v1/discovery", tags=["Discovery"])
