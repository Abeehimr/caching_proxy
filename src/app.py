from fastapi import FastAPI, Request, HTTPException, Response
from fastapi.responses import JSONResponse
import redis.asyncio as redis
import httpx
import json
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

HEADER_HIT = {'X-Cache':'HIT'}
HEADER_MISS = {'X-Cache':'MISS'}

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup: Initialize Redis connection pool with string decoding
    app.state.redis = redis.Redis(
        host='localhost',
        port=6379,
        db = 0,
        decode_responses=True
    )
    app.state.origin_url = os.getenv("ORIGIN_URL")
    pong = await app.state.redis.ping()
    print(f"Connected to Redis:{pong}")
    yield
    # Shutdown: Safely close all connections
    await app.state.redis.close()
    print("Redis connection closed")

app = FastAPI(lifespan=lifespan)

async def get_redis() -> redis.Redis:
    """Yields the Redis client instance from the application state."""
    return app.state.redis

async def call_server(path: str) -> json:
    print("calling external url")
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(url=app.state.origin_url + path)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=exc.response.status_code, detail="External API error")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="External API server unreachable")            


@app.get("/{full_path:path}")
async def get_routes(path: str):
    ans = await app.state.redis.get(path)
    if ans:
        return JSONResponse(content=json.loads(ans), headers=HEADER_HIT)
    else:
        resp = await call_server(path)
        await app.state.redis.set(path,json.dumps(resp))
        return JSONResponse(content=resp, headers=HEADER_MISS)
        





