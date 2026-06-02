## caching-proxy

Minimal HTTP caching proxy backed by Redis.

### Usage

Run the proxy (required):

```bash
uv run main.py --port 8000 --origin https://dummyjson.com
```

Clear the cache:

```bash
uv run main.py --clear-cache
```

Notes:
- Use `--clear-cache` alone; it cannot be combined with `--port` or `--origin`.
- The proxy listens on `0.0.0.0` at the port you provide.

### Project Inspiration
this project serves as a solution to https://roadmap.sh/projects/caching-server.