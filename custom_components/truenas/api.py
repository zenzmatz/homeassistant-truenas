"""TrueNAS Scale API client using JSON-RPC 2.0."""
import asyncio
import logging
from typing import Any, Dict, Optional

import aiohttp

_LOGGER = logging.getLogger(__name__)


class TrueNASAPIError(Exception):
    """Exception raised for TrueNAS API errors."""


class TrueNASAPI:
    """API client for TrueNAS Scale using JSON-RPC 2.0."""

    def __init__(
        self,
        host: str,
        api_key: str,
        port: int = 443,
        verify_ssl: bool = True,
        session: Optional[aiohttp.ClientSession] = None,
    ):
        """Initialize the TrueNAS API client."""
        self.host = host
        self.api_key = api_key
        self.port = port
        self.verify_ssl = verify_ssl
        self._session = session
        self._own_session = session is None
        self.base_url = f"https://{host}:{port}/api/v2.0"
        self._request_id = 0

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create an aiohttp session."""
        if self._session is None:
            self._session = aiohttp.ClientSession()
        return self._session

    async def close(self):
        """Close the API session."""
        if self._own_session and self._session:
            await self._session.close()
            self._session = None

    def _get_next_request_id(self) -> int:
        """Get the next request ID for JSON-RPC."""
        self._request_id += 1
        return self._request_id

    async def _call(self, method: str, params: Optional[list] = None) -> Any:
        """Make a JSON-RPC 2.0 call to the TrueNAS API."""
        session = await self._get_session()
        
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params or [],
            "id": self._get_next_request_id(),
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        try:
            async with session.post(
                f"{self.base_url}",
                json=payload,
                headers=headers,
                ssl=self.verify_ssl,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as response:
                if response.status != 200:
                    text = await response.text()
                    raise TrueNASAPIError(
                        f"API call failed with status {response.status}: {text}"
                    )

                data = await response.json()
                
                if "error" in data:
                    error = data["error"]
                    raise TrueNASAPIError(
                        f"API returned error: {error.get('message', 'Unknown error')}"
                    )

                return data.get("result")

        except aiohttp.ClientError as err:
            raise TrueNASAPIError(f"Connection error: {err}") from err
        except asyncio.TimeoutError as err:
            raise TrueNASAPIError("Request timeout") from err

    async def test_connection(self) -> bool:
        """Test the connection to TrueNAS."""
        try:
            await self.get_system_info()
            return True
        except TrueNASAPIError:
            return False

    async def get_system_info(self) -> Dict[str, Any]:
        """Get system information."""
        return await self._call("system.info")

    async def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics including CPU and memory usage."""
        stats = {}
        
        # Get CPU stats
        try:
            cpu_stats = await self._call("reporting.netdata_get_data", [
                {
                    "graphs": [
                        {"name": "cpu", "identifier": "system.cpu"}
                    ],
                    "after": -5,
                    "before": 0,
                }
            ])
            if cpu_stats:
                stats["cpu"] = cpu_stats
        except Exception as e:
            _LOGGER.warning("Failed to get CPU stats: %s", e)

        # Get memory stats
        try:
            memory_stats = await self._call("reporting.netdata_get_data", [
                {
                    "graphs": [
                        {"name": "memory", "identifier": "system.ram"}
                    ],
                    "after": -5,
                    "before": 0,
                }
            ])
            if memory_stats:
                stats["memory"] = memory_stats
        except Exception as e:
            _LOGGER.warning("Failed to get memory stats: %s", e)

        # Get load averages
        try:
            load_stats = await self._call("reporting.netdata_get_data", [
                {
                    "graphs": [
                        {"name": "load", "identifier": "system.load"}
                    ],
                    "after": -5,
                    "before": 0,
                }
            ])
            if load_stats:
                stats["load"] = load_stats
        except Exception as e:
            _LOGGER.warning("Failed to get load stats: %s", e)

        return stats

    async def get_pools(self) -> list:
        """Get storage pool information."""
        return await self._call("pool.query")

    async def get_available_updates(self) -> Dict[str, Any]:
        """Get available system updates."""
        try:
            updates = await self._call("update.check_available")
            return updates
        except Exception as e:
            _LOGGER.warning("Failed to get updates: %s", e)
            return {}

    async def get_apps(self) -> list:
        """Get installed applications."""
        try:
            apps = await self._call("app.query")
            return apps
        except Exception as e:
            _LOGGER.warning("Failed to get apps: %s", e)
            return []

    async def get_disks(self) -> list:
        """Get disk information."""
        return await self._call("disk.query")

    async def get_services(self) -> list:
        """Get service status."""
        return await self._call("service.query")
