from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.database import engine, Base
from app.routers import users, meetings, participants

# Create all database tables on startup
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    print("🚀 Meeting Scheduler API starting up...")
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    print("🛑 Meeting Scheduler API shutting down...")


# Initialize FastAPI app
app = FastAPI(
    title=settings.app_title,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return {"status": "healthy", "service": settings.app_title}


# Include routers
app.include_router(users.router, prefix=f"{settings.api_prefix}/users", tags=["users"])
app.include_router(meetings.router, prefix=f"{settings.api_prefix}/meetings", tags=["meetings"])
app.include_router(participants.router, prefix=f"{settings.api_prefix}/participants", tags=["participants"])


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "message": "Meeting Scheduler API",
        "version": settings.app_version,
        "docs": "/docs",
        "openapi_schema": "/openapi.json",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info",
    )
