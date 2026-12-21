"""Data refresh endpoint — triggers scraping of PDC + Flashscore data.

Mounted at /api/v1/refresh.
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class RefreshResponse(BaseModel):
    status: str
    message: str
    players_updated: int = 0
    matches_updated: int = 0


@router.post("", response_model=RefreshResponse, operation_id="refresh_data")
async def refresh_data() -> RefreshResponse:
    """Trigger a data refresh from PDC + Flashscore sources.

    TODO: implement scraping logic.
    """
    return RefreshResponse(
        status="ok",
        message="Refresh triggered (scraping not yet implemented)",
    )
