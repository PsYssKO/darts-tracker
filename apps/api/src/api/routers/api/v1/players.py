"""Players endpoints for the darts tracker.

Mounted at /api/v1/players (file-based routing adds the filename as segment).
"""

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from db.accessors.player import (
    create_player,
    delete_player,
    get_player,
    list_players,
    update_player,
)
from db.models.player import Player

router = APIRouter()


class PlayerCreate(BaseModel):
    name: str
    country: str
    team_name: Optional[str] = None


class PlayerUpdate(BaseModel):
    name: Optional[str] = None
    country: Optional[str] = None
    team_name: Optional[str] = None


class PlayerResponse(BaseModel):
    id: int
    name: str
    country: str
    team_name: Optional[str]

    class Config:
        from_attributes = True


@router.get("", response_model=list[PlayerResponse], operation_id="list_players")
async def list_players_endpoint(skip: int = 0, limit: int = 100) -> list[Player]:
    return await list_players(skip=skip, limit=limit)


@router.get("/{player_id}", response_model=PlayerResponse, operation_id="get_player")
async def get_player_endpoint(player_id: int) -> Player:
    player = await get_player(player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.post("", response_model=PlayerResponse, operation_id="create_player", status_code=201)
async def create_player_endpoint(data: PlayerCreate) -> Player:
    return await create_player(name=data.name, country=data.country, team_name=data.team_name)


@router.patch("/{player_id}", response_model=PlayerResponse, operation_id="update_player")
async def update_player_endpoint(player_id: int, data: PlayerUpdate) -> Player:
    player = await update_player(player_id, **data.model_dump(exclude_unset=True))
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.delete("/{player_id}", operation_id="delete_player", status_code=204)
async def delete_player_endpoint(player_id: int) -> None:
    deleted = await delete_player(player_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Player not found")
