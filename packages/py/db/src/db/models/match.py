"""Darts match model for the PDC World Cup of Darts tracker."""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Match(SQLModel, table=True):
    __tablename__ = "matches"

    id: Optional[int] = Field(default=None, primary_key=True)
    stage: str = Field(index=True)  # e.g. "group", "round_of_32", "quarter_final", "semi_final", "final"
    round_number: Optional[int] = None
    player1_id: int = Field(foreign_key="players.id", index=True)
    player2_id: int = Field(foreign_key="players.id", index=True)
    player1_score: int = Field(default=0)
    player2_score: int = Field(default=0)
    status: str = Field(default="scheduled", index=True)  # scheduled, live, completed
    scheduled_date: Optional[datetime] = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
