import asyncio
import os
import json
import logging
from mcp.server.fastmcp import FastMCP
from config import settings
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from tools.hass_tools import register_tools

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


MCP_API_KEY = settings.mcp_api_key

mcp = FastMCP("Home Assistant")

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if not MCP_API_KEY:
            return await call_next(request)
        
        auth_header = request.headers.get("X-API-Key")
        if auth_header != MCP_API_KEY:
            return JSONResponse({"error": "Unauthorized: Invalid or missing X-API-Key header"}, status_code=401)
        
        return await call_next(request)

app = mcp.streamable_http_app()
app.add_middleware(AuthMiddleware)

register_tools(mcp)

@mcp.resource("hass://entities")
async def entities_resource() -> str:
    """Provides a list of all entities as a single resource."""
    from tools.hass_tools import hass_request
    logger.info("Fetching all entities for resource")
    states = await hass_request("GET", "states")
    data = [{"entity_id": s["entity_id"], "name": s.get("attributes", {}).get("friendly_name", s["entity_id"]), "state": s["state"]} for s in states]
    return json.dumps(data, indent=2)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
