from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx
from routes import router as api_router  # 1. Import your mini-router

# The lifespan manager handles persistent connections for your server
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initializes one network connection pool when the server boots
    async with httpx.AsyncClient() as client:
        app.state.http_client = client
        yield
    # Automatically cleans up and closes open network sockets when the server stops

app = FastAPI(title="Token Optimizer", lifespan=lifespan)

app.include_router(api_router)

ALLOWED_ORIGINS = ["*"] 

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],  # Allows GET, POST, OPTIONS, etc.
    allow_headers=["*"],  # Allows Custom headers like X-API-Key
)

@app.get("/")
async def root():
    return {"status": "online", "engine": "uv-bootstrap"}

@app.get("/v1/network-test")
async def test_network():
    # Reuses the persistent client to make a fast, non-blocking outbound call
    response = await app.state.http_client.get("https://httpbin.org/json")
    return response.json()