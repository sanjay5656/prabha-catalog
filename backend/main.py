from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from backend.database import init_db
from backend.routes import admin as admin_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # This runs ONCE when the app starts
    init_db()
    yield
    # This runs when app shuts down (cleanup if needed)

app = FastAPI(
    title="Prabha Ladies Fashion and Tailoring",
    description="Product catalog API",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(admin_router.router)

# Serve frontend files as static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Serve uploaded product images
app.mount("/uploads", StaticFiles(directory="backend/uploads"), name="uploads")

@app.get("/")
def serve_catalog():
    """Serve the customer catalog page"""
    return FileResponse("frontend/index.html")

@app.get("/admin")
def serve_admin():
    """Serve the admin panel page"""
    return FileResponse("frontend/admin.html")

@app.get("/health")
def health_check():
    """Railway uses this to verify the app is running"""
    return {"status": "ok", "shop": "Prabha Ladies Fashion and Tailoring"}