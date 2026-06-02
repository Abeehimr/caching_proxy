import argparse
import os
import uvicorn
import asyncio




async def main():
    parser = argparse.ArgumentParser(description="caching-proxy")
    # 2. Add a boolean flag (True if present, False if absent)
    parser.add_argument("-p", "--port", type=int, help="port to launch the app")
    parser.add_argument("-o", "--origin", type=str, help="URL of the server to which the requests will be forwarded")
    parser.add_argument("-c", "--clear-cache", action="store_true", help="clear the cache")

    args = parser.parse_args()

    if args.clear_cache:
        if args.port is not None or args.origin is not None:
            parser.error("-c/--clear-cache cannot be used with --port or --origin")
       
        import redis.asyncio as redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        await r.flushdb()
        print("Cache cleared successfully.")
    else:
        if args.port is None or args.origin is None:
            parser.error("--port and --origin are required unless using --clear-cache")
        
        os.environ["ORIGIN_URL"] = args.origin
        uvicorn.run("src.app:app", host="0.0.0.0", port=args.port, reload=True)


if __name__ == "__main__":
    asyncio.run(main())