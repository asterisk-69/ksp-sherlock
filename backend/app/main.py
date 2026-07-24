import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.logging import setup_logging
from app.api.routes import api_router

logger = logging.getLogger("app")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    setup_logging()
    logger.info("Starting KSP Insight Copilot Backend API server...")
    yield
    # Shutdown actions
    logger.info("Stopping KSP Insight Copilot Backend API server...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for KSP Insight Copilot hackathon platform",
    version="1.0.0",
    lifespan=lifespan,
    debug=settings.DEBUG,
)

# Set up CORS middleware
if settings.BACKEND_CORS_ORIGINS:
    # Convert Pydantic URL objects to strings
    origins = [str(origin).rstrip("/") for origin in settings.BACKEND_CORS_ORIGINS]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    # Allow localhost by default if no origins are specified in environment
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include v1 API routes
app.include_router(api_router, prefix=settings.API_V1_STR)

# Register custom exception handlers for consistent error JSON formats

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc: StarletteHTTPException):
    logger.error(f"HTTP error {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": f"HTTP_{exc.status_code}",
                "message": exc.detail,
                "details": None
            }
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors_list = exc.errors()
    details = {}
    for error in errors_list:
        loc = ".".join(str(x) for x in error.get("loc", []))
        details[loc] = error.get("msg", "Validation error")
        
    logger.warning(f"Validation error on {request.url.path}: {details}")
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Input validation failed",
                "details": details
            }
        }
    )

@app.exception_handler(Exception)
async def generic_exception_handler(request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred on the server.",
                "details": None
            }
        }
    )

@app.get("/health", status_code=200, tags=["health"])
async def health_check():
    """
    Health check endpoint to ensure server is running and responsive.
    """
    return {
        "status": "healthy",
        "app_name": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "debug_mode": settings.DEBUG,
    }

