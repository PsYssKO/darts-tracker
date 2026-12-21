"""Accessor for PlayerStat table."""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import select

from db.engine import get_session_maker
from db.models.player_stat import PlayerStat


async def get_player_stat(player_id: int) -> Optional[PlayerStat]:
    async with get_session_maker()() as session:
        result = await session.execute(select(PlayerStat).where(PlayerStat.player_id == player_id))
        return result.scalar_one_or_none()


async def create_or_update_player_stat(
    player_id: int,
    matches_played: Optional[int] = None,
    matches_won: Optional[int] = None,
    legs_won: Optional[int] = None,
    legs_lost: Optional[int] = None,
    average_score: Optional[float] = None,
    checkout_percentage: Optional[float] = None,
    highest_checkout: Optional[int] = None,
) -> PlayerStat:
    async with get_session_maker()() as session:
        result = await session.execute(select(PlayerStat).where(PlayerStat.player_id == player_id))
        stat = result.scalar_one_or_none()
        if stat is None:
            stat = PlayerStat(player_id=player_id)
            session.add(stat)
        if matches_played is not None:
            stat.matches_played = matches_played
        if matches_won is not None:
            stat.matches_won = matches_won
        if legs_won is not None:
            stat.legs_won = legs_won
        if legs_lost is not None:
            stat.legs_lost = legs_lost
        if average_score is not None:
            stat.average_score = average_score
        if checkout_percentage is not None:
            stat.checkout_percentage = checkout_percentage
        if highest_checkout is not None:
            stat.highest_checkout = highest_checkout
        stat.updated_at = datetime.now(timezone.utc)
        await session.commit()
        await session.refresh(stat)
        return stat
