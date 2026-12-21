"""Player statistics model for the PDC World Cup of Darts tracker."""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class PlayerStat(SQLModel, table=True):
    __tablename__ = "player_stats"

    id: Optional[int] = Field(default=None, primary_key=True)
    player_id: int = Field(foreign_key="players.id", index=True)
    matches_played: int = Field(default=0)
    matches_won: int = Field(default=0)
    legs_won: int = Field(default=0)
    legs_lost: int = Field(default=0)
    average_score: Optional[float] = None
    checkout_percentage: Optional[float] = None
    highest_checkout: Optional[int] = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
