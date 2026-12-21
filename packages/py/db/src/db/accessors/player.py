"""Accessor for Player table."""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import select

from db.engine import get_session_maker
from db.models.player import Player


async def get_player(player_id: int) -> Optional[Player]:
    async with get_session_maker()() as session:
        result = await session.execute(select(Player).where(Player.id == player_id))
        return result.scalar_one_or_none()


async def get_player_by_name(name: str) -> Optional[Player]:
    async with get_session_maker()() as session:
        result = await session.execute(select(Player).where(Player.name == name))
        return result.scalar_one_or_none()


async def list_players(skip: int = 0, limit: int = 100) -> list[Player]:
    async with get_session_maker()() as session:
        result = await session.execute(select(Player).offset(skip).limit(limit))
        return list(result.scalars().all())


async def create_player(name: str, country: str, team_name: Optional[str] = None) -> Player:
    async with get_session_maker()() as session:
        player = Player(name=name, country=country, team_name=team_name)
        session.add(player)
        await session.commit()
        await session.refresh(player)
        return player


async def update_player(player_id: int, **kwargs) -> Optional[Player]:
    async with get_session_maker()() as session:
        player = await session.get(Player, player_id)
        if player is None:
            return None
        for key, value in kwargs.items():
            setattr(player, key, value)
        player.updated_at = datetime.now(timezone.utc)
        session.add(player)
        await session.commit()
        await session.refresh(player)
        return player


async def delete_player(player_id: int) -> bool:
    async with get_session_maker()() as session:
        player = await session.get(Player, player_id)
        if player is None:
            return False
        await session.delete(player)
        await session.commit()
        return True
