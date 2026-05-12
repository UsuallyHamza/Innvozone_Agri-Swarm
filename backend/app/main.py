"""
Agri-Swarm FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.ws_handler import router as ws_router

app = FastAPI(
    title="Agri-Swarm API",
    description="Multi-agent drone routing system for agricultural frost protection.",
    version="0.1.0",
)

# Allow the Next.js dev server to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ws_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "agri-swarm-backend"}
