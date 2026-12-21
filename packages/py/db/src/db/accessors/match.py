"""Accessor for Match table."""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import select

from db.engine import get_session_maker
from db.models.match import Match


async def get_match(match_id: int) -> Optional[Match]:
    async with get_session_maker()() as session:
        result = await session.execute(select(Match).where(Match.id == match_id))
        return result.scalar_one_or_none()


async def list_matches(
    stage: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Match]:
    async with get_session_maker()() as session:
        query = select(Match)
        if stage:
            query = query.where(Match.stage == stage)
        if status:
            query = query.where(Match.status == status)
        query = query.offset(skip).limit(limit).order_by(Match.scheduled_date)
        result = await session.execute(query)
        return list(result.scalars().all())


async def create_match(
    stage: str,
    player1_id: int,
    player2_id: int,
    round_number: Optional[int] = None,
    scheduled_date: Optional[datetime] = None,
) -> Match:
    async with get_session_maker()() as session:
        match = Match(
            stage=stage,
            player1_id=player1_id,
            player2_id=player2_id,
            round_number=round_number,
            scheduled_date=scheduled_date,
        )
        session.add(match)
        await session.commit()
        await session.refresh(match)
        return match


async def update_match_score(match_id: int, player1_score: int, player2_score: int, status: str = "completed") -> Optional[Match]:
    async with get_session_maker()() as session:
        match = await session.get(Match, match_id)
        if match is None:
            return None
        match.player1_score = player1_score
        match.player2_score = player2_score
        match.status = status
        match.updated_at = datetime.now(timezone.utc)
        session.add(match)
        await session.commit()
        await session.refresh(match)
        return match


async def update_match_status(match_id: int, status: str) -> Optional[Match]:
    async with get_session_maker()() as session:
        match = await session.get(Match, match_id)
        if match is None:
            return None
        match.status = status
        match.updated_at = datetime.now(timezone.utc)
        session.add(match)
        await session.commit()
        await session.refresh(match)
        return match
