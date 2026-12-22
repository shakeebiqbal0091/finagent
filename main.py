from fastapi import FastAPI, Depends, HTTPException, Request  # pyright: ignore[reportMissingImports]
from fastapi.middleware.cors import CORSMiddleware  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import Session
import os
import uvicorn
from dotenv import load_dotenv
from datetime import datetime

from database import get_db, engine
from api.routes import router as api_router
from models.database import Base
from agents.orchestrator import orchestrator_agent
from mcp_servers.csv_importer import csv_importer
from mcp_servers.currency_converter import currency_converter

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="FinAgent",
    description="Personal Finance Digital FTE",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api", tags=["api"])

# Create database tables
Base.metadata.create_all(bind=engine)

# Health check endpoint
@app.get("/")
async def root():
    return {"message": "FinAgent is running!", "service": "FinAgent", "timestamp": datetime.utcnow().isoformat()}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "FinAgent", "timestamp": datetime.utcnow().isoformat()}

# Dependency to get database session
@app.middleware("http")
async def db_session_middleware(request: Request, call_next):
    response = await call_next(request)
    return response

# Error handling middleware
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(  # pyright: ignore[reportUndefinedVariable]
        status_code=500,
        content={
            "success": False,
            "message": "An unexpected error occurred",
            "error": str(exc),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

# Get port from environment or default to 8000
port = int(os.environ.get("PORT", 8000))

if __name__ == "__main__":
    # Start the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info",
        workers=4
    )