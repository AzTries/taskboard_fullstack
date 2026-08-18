from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os

from .database import init_db, SessionLocal
from .utils.seed import seed_database
from .api import boards, columns, tasks

# Initialize database
init_db()

# Seed database on startup
db = SessionLocal()
seed_database(db)
db.close()

# FastAPI app
app = FastAPI(
    title="TaskFlow API",
    description="A simple task board API",
    version="1.0.0",
)

# CORS middleware
FRONTEND_URL = os.getenv("FRONTEND_URL", "https://shiny-rotary-phone-9v77vpxr4g73pv6-5173.app.github.dev")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(boards.router, prefix="/api/boards", tags=["boards"])
app.include_router(columns.router, prefix="/api/columns", tags=["columns"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])


# Health check endpoint
@app.get("/api/health")
async def health():
    return {"status": "ok"}


# Error handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)