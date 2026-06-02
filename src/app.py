from fastapi import FastAPI, Request, HTTPException
import redis.asyncio as redis
import httpx
import json
from contextlib import asynccontextmanager
from typing import AsyncGenerator

REDIS_URL = "redis://localhost:6379"

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup: Initialize Redis connection pool with string decoding
    app.state.redis = redis.from_url(
        REDIS_URL, 
        encoding="utf-8", 
        decode_responses=True
    )
    print("Connected to Redis")
    yield
    # Shutdown: Safely close all connections
    await app.state.redis.close()
    print("Redis connection closed")

app = FastAPI(lifespan=lifespan)

async def get_redis() -> redis.Redis:
    """Yields the Redis client instance from the application state."""
    return app.state.redis

async def call_server(url: str, path: str) -> json:
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(url=url+path)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=exc.response.status_code, detail="External API error")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="External API server unreachable")            


@app.get("/{full_path:path}")
async def get_routes(request: Request, path: str):
    # req_cache = get_redis()
    # if path in req_cache:
    #     return json.loads(req_cache.get[path])
    # else:
    resp = await call_server('http://dummyjson.com',path)
    # req_cache[path] = resp
    return resp
    





