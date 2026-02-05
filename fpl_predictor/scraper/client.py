import asyncio
import httpx
from typing import Optional

from .models import BootstrapStatic, PlayerSummary, Fixture


class FPLClient:
    BASE_URL = "https://fantasy.premierleague.com/api"

    def __init__(self, rate_limit_delay: float = 0.5):
        self.rate_limit_delay = rate_limit_delay
        self._last_request_time: Optional[float] = None

    async def _rate_limit(self):
        if self._last_request_time is not None:
            elapsed = asyncio.get_event_loop().time() - self._last_request_time
            if elapsed < self.rate_limit_delay:
                await asyncio.sleep(self.rate_limit_delay - elapsed)
        self._last_request_time = asyncio.get_event_loop().time()

    async def _get(self, client: httpx.AsyncClient, endpoint: str) -> dict:
        await self._rate_limit()
        response = await client.get(f"{self.BASE_URL}{endpoint}")
        response.raise_for_status()
        return response.json()

    async def get_bootstrap_static(self) -> BootstrapStatic:
        async with httpx.AsyncClient() as client:
            data = await self._get(client, "/bootstrap-static/")
            return BootstrapStatic(**data)

    async def get_player_summary(self, player_id: int) -> PlayerSummary:
        async with httpx.AsyncClient() as client:
            data = await self._get(client, f"/element-summary/{player_id}/")
            return PlayerSummary(**data)

    async def get_fixtures(self) -> list[Fixture]:
        async with httpx.AsyncClient() as client:
            data = await self._get(client, "/fixtures/")
            return [Fixture(**f) for f in data]

    async def get_all_player_summaries(
        self,
        player_ids: list[int],
        progress_callback: Optional[callable] = None
    ) -> dict[int, PlayerSummary]:
        results = {}
        async with httpx.AsyncClient() as client:
            for i, player_id in enumerate(player_ids):
                try:
                    data = await self._get(client, f"/element-summary/{player_id}/")
                    results[player_id] = PlayerSummary(**data)
                except httpx.HTTPStatusError as e:
                    if e.response.status_code == 404:
                        continue
                    raise

                if progress_callback:
                    progress_callback(i + 1, len(player_ids))

        return results

    def get_bootstrap_static_sync(self) -> BootstrapStatic:
        return asyncio.run(self.get_bootstrap_static())

    def get_player_summary_sync(self, player_id: int) -> PlayerSummary:
        return asyncio.run(self.get_player_summary(player_id))

    def get_fixtures_sync(self) -> list[Fixture]:
        return asyncio.run(self.get_fixtures())

    def get_all_player_summaries_sync(
        self,
        player_ids: list[int],
        progress_callback: Optional[callable] = None
    ) -> dict[int, PlayerSummary]:
        return asyncio.run(self.get_all_player_summaries(player_ids, progress_callback))
