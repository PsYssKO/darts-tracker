"""Player stats endpoints for the darts tracker.

Mounted at /api/v1/player_stats (file-based routing adds the filename as segment).
"""

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from db.accessors.player_stat import get_player_stat, create_or_update_player_stat
from db.models.player_stat import PlayerStat

router = APIRouter()


class PlayerStatUpdate(BaseModel):
    matches_played: Optional[int] = None
    matches_won: Optional[int] = None
    legs_won: Optional[int] = None
    legs_lost: Optional[int] = None
    average_score: Optional[float] = None
    checkout_percentage: Optional[float] = None
    highest_checkout: Optional[int] = None


class PlayerStatResponse(BaseModel):
    id: int
    player_id: int
    matches_played: int
    matches_won: int
    legs_won: int
    legs_lost: int
    average_score: Optional[float]
    checkout_percentage: Optional[float]
    highest_checkout: Optional[int]

    class Config:
        from_attributes = True


@router.get("/{player_id}", response_model=PlayerStatResponse, operation_id="get_player_stats")
async def get_player_stats_endpoint(player_id: int) -> PlayerStat:
    stat = await get_player_stat(player_id)
    if stat is None:
        stat = await create_or_update_player_stat(player_id)
    return stat


@router.patch("/{player_id}", response_model=PlayerStatResponse, operation_id="update_player_stats")
async def update_player_stats_endpoint(player_id: int, data: PlayerStatUpdate) -> PlayerStat:
    return await create_or_update_player_stat(player_id, **data.model_dump(exclude_unset=True))
