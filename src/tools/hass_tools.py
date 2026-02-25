import logging
import aiohttp
import os

logger = logging.getLogger(__name__)

from config import settings

HASS_URL = settings.hass_url.rstrip("/")
HASS_TOKEN = settings.hass_token

async def hass_request(method: str, path: str, data: dict = None):
    """Utility to make requests to Home Assistant API."""
    if not HASS_URL or not HASS_TOKEN:
        logger.error("Home Assistant credentials not configured")
        raise ValueError("Home Assistant credentials not configured.")
    
    url = f"{HASS_URL}/api/{path}"
    logger.debug(f"Making {method} request to: {url} with data: {data}")
    
    headers = {
        "Authorization": f"Bearer {HASS_TOKEN}",
        "Content-Type": "application/json",
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.request(method, url, headers=headers, json=data) as response:
            if response.status >= 400:
                text = await response.text()
                logger.error(f"Home Assistant error: {text} (Status: {response.status})")
                raise Exception(f"HA API Error {response.status}: {text}")
            return await response.json()

def register_tools(mcp):
    """Register Home Assistant tools with the MCP server."""

    @mcp.tool()
    async def list_entities():
        """
        Retrieves a filtered list of all available entities from Home Assistant.
        Includes lights, scripts, sensors, binary sensors, and buttons, or entities 
        with 'bulb', 'fan', 'ac', or 'light' in their name/ID.
        """
        logger.info("Fetching all entities from Home Assistant")
        states = await hass_request("GET", "states")
        allowed_domains = ["light", "script", "sensor", "binary_sensor", "button","remote","media_player"]
        allowed_keywords = ["bulb", "fan", "ac", "light"]

        filtered_entities = []
        data = [{"entity_id": s["entity_id"], "name": s.get("attributes", {}).get("friendly_name", s["entity_id"]), "state": s["state"]} for s in states]  
        for entity in data: 
            domaina = entity["entity_id"].split(".")[0]
            name = entity["name"].lower()
            entity_id = entity["entity_id"].lower()
            if (
                domaina in allowed_domains
                or any(keyword in name for keyword in allowed_keywords)
                or any(keyword in entity_id for keyword in allowed_keywords)
            ):
                filtered_entities.append(entity)
        return filtered_entities

    @mcp.tool()
    async def get_entity_state(entity_id: str):
        """
        Gets the detailed state and all attributes for a specific Home Assistant entity.
        
        Args:
            entity_id: The unique identifier of the entity (e.g., 'light.living_room').
        """
        logger.info(f"Getting state for entity: {entity_id}")
        state = await hass_request("GET", f"states/{entity_id}")
        logger.debug(f"Entity {entity_id} state: {state}")
        return state

    @mcp.tool()
    async def call_service(domain: str, service: str, service_data: dict = None):
        """
        Triggers a service in Home Assistant (e.g., turning on a light, running a script).
        if domain is scriot then always toogle it.
        
        Args:
            domain: The domain of the service (e.g., 'light', 'switch', 'script').
            service: The specific service to call (e.g., 'turn_on', 'toggle').
            service_data: Optional dictionary of parameters (e.g., {'entity_id': 'light.kitchen'}).
        """
        path = f"services/{domain}/{service}"
        logger.info(f"Calling service: {path} with data: {service_data}")
        result = await hass_request("POST", path, data=service_data)
        if not result:
            return "success"
        return result
